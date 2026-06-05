from setuptools import setup
import glob

APP = ['runnet.py']
# 画像ファイル（up1down1.png など）やアイコンファイルをまとめてアプリに含める
DATA_FILES = glob.glob('*.png') + ['LANmonitor-icon.icns']

OPTIONS = {
    'argv_emulation': True,
    'packages': ['rumps', 'psutil'],
    'iconfile': 'LANmonitor-icon.icns', # アプリアイコンを指定
    'plist': {
        'LSUIElement': True, # Dockにアイコンを表示しない（メニューバーアプリ用の公式設定）
    },
}

setup(
    app=APP,
    name='LAN Monitor', # アプリ名（好きに変更できます）
    data_files=DATA_FILES,
    options={'py2app': OPTIONS},
    setup_requires=['py2app'],
)
