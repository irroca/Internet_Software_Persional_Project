@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion

REM ===============================================
REM 一键部署脚本 - AI 智能体应用市场 (Windows)
REM ===============================================

echo.
echo ==============================================
echo    🚀 AI 智能体应用市场 - 一键部署
echo ==============================================
echo.

REM 获取脚本所在目录
cd /d "%~dp0"

REM 检查 Docker
echo [INFO] 检查 Docker 环境...
docker --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker 未安装，请先安装 Docker Desktop
    echo         https://docs.docker.com/desktop/windows/install/
    pause
    exit /b 1
)

docker info >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker 服务未运行，请启动 Docker Desktop
    pause
    exit /b 1
)

echo [SUCCESS] Docker 环境检查通过

REM 停止旧容器
echo.
echo [INFO] 停止旧容器...
docker-compose down --remove-orphans 2>nul
echo [SUCCESS] 旧容器已停止

REM 构建镜像
echo.
echo [INFO] 构建 Docker 镜像（首次构建可能需要几分钟）...
docker-compose build --no-cache
if errorlevel 1 (
    echo [ERROR] 镜像构建失败
    pause
    exit /b 1
)
echo [SUCCESS] 镜像构建完成

REM 启动服务
echo.
echo [INFO] 启动所有服务...
docker-compose up -d
if errorlevel 1 (
    echo [ERROR] 服务启动失败
    pause
    exit /b 1
)
echo [SUCCESS] 服务启动中...

REM 等待服务就绪
echo.
echo [INFO] 等待服务就绪（约 60 秒）...
timeout /t 60 /nobreak >nul

REM 显示服务状态
echo.
echo ==============================================
echo    📊 服务状态
echo ==============================================
docker-compose ps

REM 显示访问信息
echo.
echo ==============================================
echo    ✅ 部署完成！
echo ==============================================
echo.
echo   🌐 前端地址:     http://localhost
echo   🔧 后端 API:     http://localhost:8080/api
echo   📊 phpMyAdmin:   http://localhost:8081
echo.
echo   👤 测试账号:
echo      用户名: admin
echo      密码:   123456
echo.
echo   📝 常用命令:
echo      查看日志:  docker-compose logs -f
echo      停止服务:  docker-compose down
echo      重启服务:  docker-compose restart
echo.

REM 询问是否打开浏览器
set /p open_browser="是否打开浏览器访问? (Y/N): "
if /i "%open_browser%"=="Y" (
    start http://localhost
)

pause
