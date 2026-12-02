@echo off
chcp 65001 >nul
title Web Text Extractor

set "PY="
python -c "import sys" >nul 2>nul
if not errorlevel 1 set "PY=python"

if defined PY goto GETURL
py -3 -c "import sys" >nul 2>nul
if not errorlevel 1 set "PY=py -3"

:GETURL
if not defined PY goto NOPY

set "url=%~1"
if not "%url%"=="" goto DEPCHECK

echo 请粘贴网页或推文的网址，然后按回车
set /p url=网址: 
if "%url%"=="" goto EMPTY

:DEPCHECK
%PY% -c "import requests, trafilatura" >nul 2>nul
if errorlevel 1 goto INSTALL
goto RUN

:INSTALL
echo.
echo 首次运行，正在安装依赖，请稍候...
%PY% -m pip install -r "%~dp0requirements.txt"
if errorlevel 1 goto PIPFAIL

:RUN
echo.
echo 正在提取，请稍候...
echo.
%PY% "%~dp0extract.py" "%url%"
echo.
echo ====================================
echo 提取完成，你可以复制上面的文字。
pause
exit /b 0

:NOPY
echo.
echo [错误] 没有找到 Python。
echo 请到 https://www.python.org/downloads/ 下载并安装
echo 安装时务必勾选 Add python.exe to PATH 这一项
pause
exit /b 1

:PIPFAIL
echo.
echo [错误] 依赖安装失败，请检查网络后重试。
pause
exit /b 1

:EMPTY
echo.
echo [提示] 没有输入网址，已退出。
pause
exit /b 1
