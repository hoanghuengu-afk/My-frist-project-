@echo off
chcp 65001 >nul
echo Dong goi English Listening Maker thanh EXE...
python -m pip install pyinstaller
python -m PyInstaller --noconfirm --clean --windowed --name EnglishListeningMaker main.py
echo.
echo File EXE nam trong thu muc dist\EnglishListeningMaker\
pause
