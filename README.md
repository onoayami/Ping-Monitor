# Ping Monitor

インターネット回線の応答速度(Ping)を、Macのメニューバーに絵文字で表示する常駐アプリです。

`1.1.1.1`(Cloudflareの公開DNSサーバー)に約2秒おきにPingを送り、結果に応じて絵文字を切り替えます。

| 状態 | 応答時間 | 絵文字(初期設定) |
|---|---|---|
| 待機 | 測定前 | 🌀 |
| 爆速 | 20ms未満 | 🚀 |
| 普通 | 20ms以上 60ms未満 | 🐎 |
| 遅い | 60ms以上 150ms未満 | 🐢 |
| 激遅 | 150ms以上 | 🐌 |
| 切断 | 応答なし(2秒でタイムアウト) | ‼️ |

測っているのは応答時間です。通信速度(Mbps)は測りません。

## インストール

1. [Releases](https://github.com/onoayami/Ping-Monitor/releases/latest) からzipをダウンロードして展開します。
   - Mチップ搭載Mac: `Ping-Monitor-AppleSilicon.zip`
   - Intel Mac: `Ping-Monitor-Intel.zip`
2. `Ping Monitor.app` を「アプリケーション」フォルダに移動します。
3. アプリを開きます。Appleの公証を受けていないため、初回は警告が出ます。警告を閉じ、「システム設定」→「プライバシーとセキュリティ」の「このまま開く」を押してください。

## メニュー

- **現在の応答速度 (Ping) を確認**: 現在のPing値を表示します
- **Wi-Fi設定を開く**: macOSのWi-Fi設定を開きます
- **絵文字の設定**: 状態ごとの絵文字を変更します
- **ログイン時に自動起動**: 自動起動のオン・オフを切り替えます
- **Ping Monitor を終了**: アプリを終了します

## 自動起動と常時起動

- 一度開くと、次回からログイン時に自動で起動します。
- 異常終了した場合は、自動で再起動します。
- メニューから終了した場合は、次のログインか、自分で開くまで起動しません。
- Dockにアイコンは表示されません。

## アンインストール

1. メニューの「ログイン時に自動起動」をオフにして、アプリを終了します。
2. `Ping Monitor.app` をゴミ箱に入れます。
3. 設定も消す場合は `~/.pingmonitor_settings.json` を削除します。

## 開発

ソースから実行する場合(自動起動は、ビルドした `.app` でのみ使えます):

```bash
pip install rumps psutil
python runnet.py
```

`.app` を `dist/` に作る場合:

```bash
pip install 'setuptools<80' py2app rumps psutil
python setup.py py2app
```

`setup.py` の `VERSION` と `RELEASE_NOTES.md` を更新し、`v1` のようなタグをpushするか、GitHubの画面でそのタグのリリースを公開すると、GitHub Actionsがビルドし、リリースにアプリを添付します。
