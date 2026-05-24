@echo off
chcp 65001 >nul
title 流水线系统 v2

echo ========================================
echo   🚀 流水线系统 v2.0
echo   多域AI工作流协作平台
echo   支持: I2P(内容) L2C(销售) A2C(客户) H2R(人力)
echo ========================================
echo.

:: 检查 Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 没有找到 Python，请先安装 Python 3.8+
    pause
    exit /b
)

:: 安装依赖
echo 📦 检查依赖...
python -m pip install -r requirements.txt -q 2>nul

:: 启动
echo.
echo ✅ 启动成功！
echo    http://localhost:5000
echo.
echo 💡 按 Ctrl+C 停止服务
echo ========================================
echo.

python app.py
pause
