from setuptools import setup
import glob

VERSION = '1.0.0'
APP = ['runnet.py']
# 画像ファイル（up1down1.png など）やアイコンファイルをまとめてアプリに含める
DATA_FILES = glob.glob('*.png') + ['LANmonitor-icon.icns']

OPTIONS = {
    # argv_emulation は使わない（launchd から起動したとき、起動が最大60秒待たされるため）
    'packages': ['rumps', 'psutil'],
    'iconfile': 'LANmonitor-icon.icns', # アプリアイコンを指定
    'plist': {
        'CFBundleIdentifier': 'com.onoayami.lanmonitor',
        'CFBundleShortVersionString': VERSION,
        'CFBundleVersion': VERSION,
        'LSUIElement': True, # Dockにアイコンを表示しない（メニューバーアプリ用の公式設定）
    },
}

setup(
    app=APP,
    name='LAN Monitor', # アプリ名（好きに変更できます）
    version=VERSION,
    data_files=DATA_FILES,
    options={'py2app': OPTIONS},
    setup_requires=['py2app'],
)
