import rumps
import subprocess
import time
import threading
import re
import AppKit
import psutil
import json
import os

# 注: Dockアイコンを消す処理は setup.py の LSUIElement に任せるので、ここにあった AppKit のおまじないは削除しました。

class PingMonitor(rumps.App):
    def __init__(self):
        # 🟢 設定ファイルのパスと初期設定
        # アプリ化してもエラーが起きないよう、ユーザーのホームディレクトリに保存する設定にします
        self.config_file = os.path.expanduser("~/.pingmonitor_settings.json")
        self.emojis = {
            "待機": "🌀",
            "爆速": "🚀",
            "普通": "🐎",
            "遅い": "🐢",
            "切断": "‼️"
        }
        self.load_settings()
        
        # quit_button=None を指定してデフォルトのQuitを隠し、後で独自の終了ボタンを追加します
        super(PingMonitor, self).__init__("LAN Monitor", title=self.emojis["待機"], quit_button=None)
        
        # 🟢 メニューバーのリスト項目を細かく設定
        self.menu = [
            rumps.MenuItem("現在の応答速度 (Ping) を確認", callback=self.show_ping),
            None,  # 区切り線
            rumps.MenuItem("Wi-Fi設定を開く", callback=self.open_wifi_settings),
            rumps.MenuItem("絵文字の設定", callback=self.open_settings),
            None,  # 区切り線
            rumps.MenuItem("LAN Monitor を終了", callback=self.clean_quit)
        ]
        
        # 📡 Ping値（初期値は0）
        self.current_ping_ms = 0.0
        
        # バックグラウンドでPingを測り続ける「裏方」を開始
        self.ping_thread = threading.Thread(target=self.ping_loop, daemon=True)
        self.ping_thread.start()
        
        # アイコンを更新するタイマー
        self.timer = rumps.Timer(self.animate, 1.0)
        self.timer.start()

    def load_settings(self):
        # 設定ファイルがあれば読み込む
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, "r", encoding="utf-8") as f:
                    saved_emojis = json.load(f)
                    self.emojis.update(saved_emojis)
            except Exception:
                pass

    def save_settings(self):
        # 設定ファイルに保存する
        try:
            with open(self.config_file, "w", encoding="utf-8") as f:
                json.dump(self.emojis, f, ensure_ascii=False, indent=4)
        except Exception:
            pass

    def open_settings(self, sender):
        alert = AppKit.NSAlert.alloc().init()
        alert.setMessageText_("絵文字の設定")
        alert.setInformativeText_("それぞれの速度状態に表示する絵文字を入力してください")
        alert.addButtonWithTitle_("保存")
        alert.addButtonWithTitle_("キャンセル")

        # 5つの入力欄用のビューを作成 (幅220, 高さ160)
        view = AppKit.NSView.alloc().initWithFrame_(((0, 0), (220, 160)))
        
        fields = []
        labels = [
            ("待機", "(1) 待機中:"), 
            ("爆速", "(2) 爆速 (<20ms):"), 
            ("普通", "(3) 普通 (<60ms):"), 
            ("遅い", "(4) 遅い (<150ms):"), 
            ("切断", "(5) 切断・エラー:")
        ]
        
        y = 130
        for key, text in labels:
            # ラベル (左側) - 背景を透明にし、編集不可に設定
            lbl = AppKit.NSTextField.alloc().initWithFrame_(((0, y), (130, 20)))
            lbl.setStringValue_(text)
            lbl.setBezeled_(False)
            lbl.setDrawsBackground_(False)
            lbl.setEditable_(False)
            lbl.setSelectable_(False)
            view.addSubview_(lbl)
            
            # テキストボックス (右側)
            txt = AppKit.NSTextField.alloc().initWithFrame_(((130, y), (80, 22)))
            txt.setStringValue_(self.emojis[key])
            view.addSubview_(txt)
            
            fields.append((key, txt))
            y -= 30
            
        # アラート画面にビュー（入力欄一式）をセット
        alert.setAccessoryView_(view)
        
        # 画面の後ろに隠れないように最前面へ持ってくるおまじない
        AppKit.NSApp.activateIgnoringOtherApps_(True)
        
        response = alert.runModal()
        
        # 1000 = 保存ボタン (1つ目のボタン)
        if response == 1000:
            for key, txt in fields:
                val = txt.stringValue().strip()
                if val:
                    self.emojis[key] = val
                    
            self.save_settings()
            rumps.alert("設定完了", "新しい絵文字を保存しました！\n数秒後に上部のアイコンに反映されます。")

    def clean_quit(self, sender):
        # 終了時にタイマー類を止め、OSに対して「メニューからアイコンを明示的に消して」と伝えます
        # これをしないと一部の最新のmacOS（Tahoeなど）でゴーストアイコンが残ってしまうことがあります
        self.timer.stop()
        if hasattr(self, '_nsapp') and hasattr(self._nsapp, 'nsstatusitem'):
            AppKit.NSStatusBar.systemStatusBar().removeStatusItem_(self._nsapp.nsstatusitem)
        AppKit.NSApplication.sharedApplication().terminate_(None)

    def ping_loop(self):
        # 裏方係の仕事：ずっとPingを打ち続けて、最新のmsを記録する
        while True:
            try:
                # 1.1.1.1 にPingを1回送る（最大2秒まで待つ）
                result = subprocess.run(
                    ["ping", "-c", "1", "1.1.1.1"],
                    capture_output=True, text=True, timeout=2.0
                )
                if result.returncode == 0:
                    # 結果の文字から "time=〇〇 ms" の数値を抜き出す
                    match = re.search(r'time=([\d\.]+)\s*ms', result.stdout)
                    if match:
                        self.current_ping_ms = float(match.group(1))
                    else:
                        self.current_ping_ms = 9999.0
                else:
                    self.current_ping_ms = 9999.0
            except Exception:
                # オフラインなどでエラーになった時
                self.current_ping_ms = 9999.0
            
            # 2秒おきにもう一度Pingを打つ
            time.sleep(2)

    def animate(self, timer):
        # 🌟 [超軽量化] Pingの計測と同じく「2秒に1回」の更新に固定
        timer.interval = 2.0  
        
        # 現在記録されているPing値を取得
        ping = self.current_ping_ms
        
        # Ping値に応じて表示する絵文字を判定
        if ping == 0.0:
            new_title = self.emojis["待機"]
        elif ping < 20.0:
            new_title = self.emojis["爆速"]
        elif ping < 60.0:
            new_title = self.emojis["普通"]
        elif ping < 150.0:
            new_title = self.emojis["遅い"]
        else:
            new_title = self.emojis["切断"]

        # 🌟 [超軽量化] 別の絵文字に変わるタイミングでしか描画しない（無駄な更新をストップ）
        if self.title != new_title:
            self.title = new_title

    # ------ 既存の機能 ------

    # ポップアップでPing値を表示する機能に変更
    def show_ping(self, sender):
        ping = self.current_ping_ms
        
        if ping == 0.0:
            title = "確認中..."
            message = "Pingの測定を準備中です。少し待ってから再度お試しください。"
        elif ping >= 9999.0:
            title = "接続エラー"
            message = "インターネット回線が切断されているか、応答がありません。"
        else:
            # 速度に応じたメッセージ
            if ping < 20.0:
                comment = "爆速です🔥🚀"
            elif ping < 60.0:
                comment = "普通です。通信問題なしです🐳✨"
            elif ping < 150.0:
                comment = "少しラグがあるかもしれません🐢"
            else:
                comment = "かなり遅いかもしれません...🐌"
                
            title = "現在のPing値"
            message = f"【 {ping:.1f} ms 】\n\n{comment}"

        alert = AppKit.NSAlert.alloc().init()
        alert.setMessageText_(title)
        alert.setInformativeText_(message)
        alert.addButtonWithTitle_("OK")
        alert.addButtonWithTitle_("Wi-Fi設定を開く")
        
        AppKit.NSApp.activateIgnoringOtherApps_(True)
        response = alert.runModal()
        
        # 1000 = OK (1つ目のボタン)
        # 1001 = Wi-Fi設定を開く (2つ目のボタン)
        if response == 1001:
            self.open_wifi_settings(sender)

    def open_wifi_settings(self, sender):
        """macOSのシステム設定（システム環境設定）のWi-Fi設定画面を開く"""
        try:
            # macOS Ventura以降のWi-Fi設定を開くURLスキーム
            subprocess.run(["open", "x-apple.systempreferences:com.apple.wifi-settings-extension"])
        except Exception:
            try:
                # 失敗した場合やMontery以前の場合はネットワーク設定を開く
                subprocess.run(["open", "/System/Library/PreferencePanes/Network.prefPane"])
            except Exception as e:
                rumps.alert("エラー", "Wi-Fi設定画面を開けませんでした。")

if __name__ == "__main__":
    PingMonitor().run()
