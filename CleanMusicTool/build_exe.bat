@echo off
echo Building Clean Music Tool EXE...
echo.

python -m pip install --upgrade pip
python -m pip install -r requirements.txt

echo.
echo Cleaning old build files...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

echo.
echo Creating EXE...
pyinstaller ^
--onefile ^
--windowed ^
--name "Clean Music Tool" ^
main.py

echo.
echo Build completed.
echo Your EXE should be inside the dist folder.
pause
