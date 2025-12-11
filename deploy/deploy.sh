#!/bin/bash

# ===============================================
# 一键部署脚本 - AI 智能体应用市场
# ===============================================

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 打印带颜色的信息
info() { echo -e "${BLUE}[INFO]${NC} $1"; }
success() { echo -e "${GREEN}[SUCCESS]${NC} $1"; }
warn() { echo -e "${YELLOW}[WARN]${NC} $1"; }
error() { echo -e "${RED}[ERROR]${NC} $1"; exit 1; }

# 获取脚本所在目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

# 切换到 deploy 目录
cd "$SCRIPT_DIR"

echo ""
echo "=============================================="
echo "   🚀 AI 智能体应用市场 - 一键部署"
echo "=============================================="
echo ""

# 检查 Docker 是否安装
check_docker() {
    info "检查 Docker 环境..."
    if ! command -v docker &> /dev/null; then
        error "Docker 未安装，请先安装 Docker: https://docs.docker.com/get-docker/"
    fi
    
    if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
        error "Docker Compose 未安装，请先安装 Docker Compose"
    fi
    
    if ! docker info &> /dev/null; then
        error "Docker 服务未运行，请启动 Docker Desktop 或 Docker 服务"
    fi
    
    success "Docker 环境检查通过"
}

# 停止旧容器
stop_old() {
    info "停止旧容器..."
    docker-compose down --remove-orphans 2>/dev/null || true
    success "旧容器已停止"
}

# 构建镜像
build_images() {
    info "构建 Docker 镜像（首次构建可能需要几分钟）..."
    docker-compose build --no-cache
    success "镜像构建完成"
}

# 启动服务
start_services() {
    info "启动所有服务..."
    docker-compose up -d
    success "服务启动中..."
}

# 等待服务就绪
wait_for_services() {
    info "等待服务就绪..."
    
    # 等待 MySQL
    echo -n "  等待 MySQL"
    for i in {1..30}; do
        if docker-compose exec -T mysql mysqladmin ping -h localhost -u root -proot123456 &>/dev/null; then
            echo -e " ${GREEN}✓${NC}"
            break
        fi
        echo -n "."
        sleep 2
    done
    
    # 等待后端
    echo -n "  等待后端服务"
    for i in {1..60}; do
        if curl -s http://localhost:8080/api/apps &>/dev/null; then
            echo -e " ${GREEN}✓${NC}"
            break
        fi
        echo -n "."
        sleep 2
    done
    
    # 等待前端
    echo -n "  等待前端服务"
    for i in {1..30}; do
        if curl -s http://localhost &>/dev/null; then
            echo -e " ${GREEN}✓${NC}"
            break
        fi
        echo -n "."
        sleep 2
    done
    
    success "所有服务已就绪"
}

# 显示服务状态
show_status() {
    echo ""
    echo "=============================================="
    echo "   📊 服务状态"
    echo "=============================================="
    docker-compose ps
}

# 显示访问信息
show_info() {
    echo ""
    echo "=============================================="
    echo "   ✅ 部署完成！"
    echo "=============================================="
    echo ""
    echo "  🌐 前端地址:     http://localhost"
    echo "  🔧 后端 API:     http://localhost:8080/api"
    echo "  📊 phpMyAdmin:   http://localhost:8081"
    echo ""
    echo "  👤 测试账号:"
    echo "     用户名: admin"
    echo "     密码:   123456"
    echo ""
    echo "  📝 常用命令:"
    echo "     查看日志:  docker-compose logs -f"
    echo "     停止服务:  docker-compose down"
    echo "     重启服务:  docker-compose restart"
    echo ""
}

# 主流程
main() {
    check_docker
    stop_old
    build_images
    start_services
    wait_for_services
    show_status
    show_info
}

# 执行
main
