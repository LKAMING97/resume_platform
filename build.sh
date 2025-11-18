#!/bin/bash

# 构建脚本 - 用于构建和启动简历智能分析平台

# 设置颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 打印带颜色的信息
print_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 检查Docker是否安装
check_docker() {
    if ! command -v docker &> /dev/null; then
        print_error "Docker 未安装，请先安装 Docker"
        exit 1
    fi
    
    if ! command -v docker-compose &> /dev/null; then
        print_error "Docker Compose 未安装，请先安装 Docker Compose"
        exit 1
    fi
    
    print_info "Docker 和 Docker Compose 检查通过"
}

# 构建Docker镜像
build_images() {
    print_info "开始构建Docker镜像..."
    docker-compose build
    if [ $? -eq 0 ]; then
        print_info "Docker镜像构建成功"
    else
        print_error "Docker镜像构建失败"
        exit 1
    fi
}

# 启动服务
start_services() {
    print_info "启动服务..."
    docker-compose up -d
    if [ $? -eq 0 ]; then
        print_info "服务启动成功"
        print_info "可以通过 http://localhost:5003 访问应用"
    else
        print_error "服务启动失败"
        exit 1
    fi
}

# 停止服务
stop_services() {
    print_info "停止服务..."
    docker-compose down
    if [ $? -eq 0 ]; then
        print_info "服务已停止"
    else
        print_error "停止服务时出错"
        exit 1
    fi
}

# 查看服务状态
check_status() {
    print_info "检查服务状态..."
    docker-compose ps
}

# 查看日志
view_logs() {
    print_info "查看服务日志..."
    docker-compose logs -f
}

# 主菜单
main_menu() {
    echo "=========================================="
    echo "      简历智能分析平台构建脚本"
    echo "=========================================="
    echo "1. 构建并启动服务"
    echo "2. 启动服务"
    echo "3. 停止服务"
    echo "4. 查看服务状态"
    echo "5. 查看服务日志"
    echo "6. 仅构建Docker镜像"
    echo "0. 退出"
    echo "=========================================="
}

# 主程序逻辑
main() {
    # 检查依赖
    check_docker
    
    # 如果没有参数，则显示菜单
    if [ $# -eq 0 ]; then
        while true; do
            main_menu
            read -p "请选择操作 [0-6]: " choice
            case $choice in
                1)
                    build_images
                    start_services
                    ;;
                2)
                    start_services
                    ;;
                3)
                    stop_services
                    ;;
                4)
                    check_status
                    ;;
                5)
                    view_logs
                    ;;
                6)
                    build_images
                    ;;
                0)
                    print_info "退出脚本"
                    exit 0
                    ;;
                *)
                    print_warning "无效选择，请重新输入"
                    ;;
            esac
            echo ""
            read -p "按回车键继续..."
        done
    else
        # 根据参数执行相应操作
        case $1 in
            build)
                build_images
                ;;
            start)
                start_services
                ;;
            stop)
                stop_services
                ;;
            status)
                check_status
                ;;
            logs)
                view_logs
                ;;
            *)
                print_error "无效参数: $1"
                echo "用法: $0 [build|start|stop|status|logs]"
                exit 1
                ;;
        esac
    fi
}

# 执行主程序
main "$@"