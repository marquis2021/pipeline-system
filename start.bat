@echo off
chcp 65001 >nul
title 流水线系统

echo ========================================
echo   🚀 流水线系统 - AI工作流协作平台
echo   A(文案) → B(脚本) → C(剪辑) → D(发布)
echo ========================================
echo.

:: 检查 Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 没有找到 Python，请先安装 Python 3.9+
    pause
    exit /b
)

:: 安装依赖
echo 📦 检查依赖...
python -m pip install -r requirements.txt -q 2>nul

:: 启动
echo.
echo ✅ 启动成功！请在浏览器中打开：
echo    http://localhost:5000
echo.
echo 💡 按 Ctrl+C 停止服务
echo ========================================
echo.

python app.py

pause
