@echo off
rem Double-click this file to start AI Smart Career Navigator.
rem First start: creates the .venv folder and installs the libraries.
rem Every start: runs the app. Streamlit opens the browser by itself.
rem "localhost" keeps the app on this computer; other devices cannot open it.

title AI Smart Career Navigator
cd /d "%~dp0"
if not exist "app.py" goto wrong_folder

rem installed.txt is a copy of requirements.txt, made after a complete installation.
".venv\Scripts\python.exe" -c "" >nul 2>&1 || goto install
fc /b requirements.txt ".venv\installed.txt" >nul 2>&1 || goto install
goto run

:install
set "CHECK=import sys; sys.exit(sys.version_info < (3, 10))"
set "PYTHON=python"
%PYTHON% -c "%CHECK%" >nul 2>&1 && goto create
set "PYTHON=py -3"
%PYTHON% -c "%CHECK%" >nul 2>&1 && goto create
goto no_python

:create
echo Setting up the app. This is needed only once and can take several minutes.
echo Stay connected to the internet and keep this window open.
echo.
".venv\Scripts\python.exe" -m pip --version >nul 2>&1 || %PYTHON% -m venv --clear .venv || goto not_installed
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -r requirements.txt || goto not_installed
copy /y requirements.txt ".venv\installed.txt" >nul

:run
echo.
echo Starting the app. Your browser opens by itself; the first time can take a minute.
echo Keep this window open while you use the app. Close it to stop the app.
echo.
".venv\Scripts\python.exe" -m streamlit run app.py --server.address localhost || goto stopped
exit /b 0

:wrong_folder
echo start.bat must be in the same folder as app.py.
echo If the project is a ZIP file, extract the whole ZIP first.
goto failed

:no_python
echo Python 3.10 or newer was not found.
echo To install it, double-click python-3.14.6-amd64.exe in this folder.
echo On its first screen, tick "Add python.exe to PATH". Then click "Install Now".
echo Then double-click start.bat again.
goto failed

:not_installed
echo.
echo The setup did not finish. Check the internet connection, and keep the project
echo in a short place such as the Desktop. Then double-click start.bat again.
goto failed

:stopped
echo.
echo The app has stopped. If you did not stop it, the message above says why.

:failed
echo.
pause
exit /b 1
