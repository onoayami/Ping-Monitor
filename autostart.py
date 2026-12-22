"""ログイン時の自動起動と、異常終了時の自動再起動（macOS の LaunchAgent を使用）"""
import os
import plistlib
import subprocess
import sys
import time

import AppKit

LABEL = "com.onoayami.pingmonitor"
PLIST_PATH = os.path.expanduser(f"~/Library/LaunchAgents/{LABEL}.plist")
OLD_LABEL = "com.onoayami.lanmonitor"  # 旧名「LAN Monitor」(v1) の登録名
OLD_PLIST_PATH = os.path.expanduser(f"~/Library/LaunchAgents/{OLD_LABEL}.plist")
LAUNCHD_ENV = "PINGMONITOR_LAUNCHD"  # launchd から起動されたことを示す目印


def _executable():
    return str(AppKit.NSBundle.mainBundle().executablePath())


def can_register():
    """.app として、再起動後も残る場所から起動しているときだけ登録できる"""
    if not getattr(sys, "frozen", None):
        return False
    path = _executable()
    # AppTranslocation: ダウンロード直後のアプリをmacOSが一時的な場所で動かしている状態
    return "/AppTranslocation/" not in path and not path.startswith("/Volumes/")


def write_plist():
    """登録ファイルを書き込む。内容が変わったら True を返す"""
    data = plistlib.dumps({
        "Label": LABEL,
        "ProgramArguments": [_executable()],
        "EnvironmentVariables": {LAUNCHD_ENV: "1"},
        "RunAtLoad": True,
        # 異常終了なら再起動し、メニューからの終了（正常終了）なら再起動しない
        "KeepAlive": {"SuccessfulExit": False},
        "LimitLoadToSessionType": "Aqua",
        "ProcessType": "Interactive",
    })
    if os.path.exists(PLIST_PATH):
        with open(PLIST_PATH, "rb") as f:
            if f.read() == data:
                return False
    os.makedirs(os.path.dirname(PLIST_PATH), exist_ok=True)
    with open(PLIST_PATH, "wb") as f:
        f.write(data)
    return True


def remove_plist():
    if os.path.exists(PLIST_PATH):
        os.remove(PLIST_PATH)


def _launchctl(*args):
    return subprocess.run(["launchctl", *args], capture_output=True, timeout=10).returncode == 0


def remove_old_version():
    """旧名「LAN Monitor」の自動起動を解除して終了させる（新旧が同時に動かないように）"""
    if not can_register() or not os.path.exists(OLD_PLIST_PATH):
        return
    try:
        os.remove(OLD_PLIST_PATH)
        _launchctl("bootout", f"gui/{os.getuid()}/{OLD_LABEL}")
    except (OSError, subprocess.SubprocessError):
        pass


def hand_over():
    """launchd 側でアプリを起動する。True なら、呼び出し元のプロセスは終了してよい"""
    if os.environ.get(LAUNCHD_ENV) or not can_register():
        return False
    domain = f"gui/{os.getuid()}"
    service = f"{domain}/{LABEL}"
    try:
        if write_plist():
            _launchctl("bootout", service)  # アプリの場所が変わったときの古い登録を外す
        for _ in range(5):
            _launchctl("bootstrap", domain, PLIST_PATH)  # 登録済みなら失敗するが問題ない
            if _launchctl("kickstart", service):  # 起動済みなら何もしない
                return True
            time.sleep(1)
    except (OSError, subprocess.SubprocessError):
        pass
    return False  # 任せられなければ、このまま普通に起動する
