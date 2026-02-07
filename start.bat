chcp 65001
@echo off
:: Qwen3-Embedding-4B 服务启动脚本
:: 一键启动所有服务

echo ========================================
echo Qwen3-Embedding-4B 服务启动器
echo ========================================

:: 检查虚拟环境
if not exist "venv\Scripts\activate.bat" (
    echo 错误: 未找到项目虚拟环境!
    echo 请确保在项目根目录运行此脚本
    pause
    exit /b 1
)

:: 激活虚拟环境
call venv\Scripts\activate.bat

:: 检查Python环境
python --version >nul 2>&1
if errorlevel 1 (
    echo 错误: Python环境不可用!
    pause
    exit /b 1
)

echo 正在启动所有服务...
echo.

:: 启动主服务
python scripts/auto_start_all_services.py

pause