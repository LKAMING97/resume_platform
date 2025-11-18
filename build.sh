#!/bin/bash

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 打印函数
print_error() {
    echo -e "${RED}[错误]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[警告]${NC} $1"
}

print_info() {
    echo -e "${GREEN}[信息]${NC} $1"
}

# 检查Python环境
check_python() {
    if ! command -v python3 &> /dev/null; then
        print_error "Python3 未安装，请先安装 Python 3.7+"
        exit 1
    fi
    
    PYTHON_VERSION=$(python3 --version 2>&1 | cut -d' ' -f2)
    print_info "Python 版本: $PYTHON_VERSION"
}

# 检查环境变量文件
check_env_file() {
    if [ ! -f ".env" ]; then
        if [ -f ".env.example" ]; then
            print_warning ".env 文件不存在，将从 .env.example 复制"
            cp .env.example .env
            print_info "请编辑 .env 文件配置数据库和API信息"
        else
            print_error ".env.example 文件不存在，请手动创建 .env 文件"
            exit 1
        fi
    fi
}

# 安装依赖
install_dependencies() {
    print_info "正在安装项目依赖..."
    if python3 -m pip install -r requirements.txt; then
        print_info "依赖安装成功"
        return 0
    else
        print_error "依赖安装失败"
        return 1
    fi
}

# 显示菜单
display_menu() {
    echo ""
    echo "====================================="
    echo "        简历智能分析平台构建工具"
    echo "====================================="
    echo "1. 检查环境并安装依赖"
    echo "2. 启动应用 (使用 start.sh)"
    echo "0. 退出"
    echo "====================================="
}

# 主函数
main() {
    print_info "开始构建项目环境..."
    
    while true; do
        display_menu
        read -p "请选择操作: " choice
        
        case $choice in
            1)
                check_python
                check_env_file
                install_dependencies
                ;;
            2)
                print_info "请使用 ./start.sh 启动应用"
                ;;
            0)
                print_info "退出程序"
                exit 0
                ;;
            *)
                print_error "无效的选择，请重新输入"
                ;;
        esac
        
        echo ""
        read -p "按Enter键继续..."
    done
}

# 执行主函数
main