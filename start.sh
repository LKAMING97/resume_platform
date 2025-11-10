#!/bin/bash

# 简历智能分析平台启动脚本

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[0;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}==========================================${NC}"
echo -e "${BLUE}简历智能分析平台${NC}"
echo -e "${BLUE}==========================================${NC}"

# 检查脚本所在目录，确保在正确的目录下运行
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# 检查Python
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}错误: 未找到Python3，请先安装Python${NC}"
    exit 1
fi

# 检查Python版本
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d. -f1)
PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d. -f2)

echo -e "${GREEN}✓ Python版本: ${PYTHON_VERSION}${NC}"

# 检查pip
if ! command -v pip3 &> /dev/null; then
    echo -e "${YELLOW}警告: 未找到pip3，尝试使用pip${NC}"
    if ! command -v pip &> /dev/null; then
        echo -e "${RED}错误: 未找到pip，请先安装pip${NC}"
        exit 1
    fi
    PIP_CMD="pip"
else
    PIP_CMD="pip3"
fi

echo -e "${GREEN}✓ 使用包管理器: ${PIP_CMD}${NC}"

# 检查MySQL客户端（用于测试连接）
if ! command -v mysql &> /dev/null; then
    echo -e "${YELLOW}警告: 未找到MySQL客户端，请确保MySQL已安装并运行${NC}"
else
    echo -e "${GREEN}✓ MySQL客户端已安装${NC}"
fi

# 检查requirements.txt文件
if [ ! -f "requirements.txt" ]; then
    echo -e "${RED}错误: 未找到requirements.txt文件${NC}"
    echo -e "${BLUE}正在创建默认requirements.txt...${NC}"
    cat > requirements.txt << EOF
flask
mysql-connector-python
python-dotenv
requests
python-docx
PyPDF2
pandoc
EOF
    echo -e "${GREEN}✓ requirements.txt已创建${NC}"
fi

# 检查依赖并安装
echo -e "${BLUE}检查Python依赖...${NC}"
if $PIP_CMD install -q -r requirements.txt; then
    echo -e "${GREEN}✓ 依赖安装成功${NC}"
else
    echo -e "${YELLOW}警告: 部分依赖安装可能失败，尝试使用--user选项...${NC}"
    $PIP_CMD install -q --user -r requirements.txt
    echo -e "${GREEN}✓ 依赖安装完成（使用--user选项）${NC}"
fi

# 创建必要的目录
echo -e "${BLUE}检查目录结构...${NC}"
mkdir -p static/uploads
mkdir -p templates
mkdir -p static/css
mkdir -p logs

echo -e "${GREEN}✓ 目录结构检查完成${NC}"

# 检查环境变量文件
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}警告: 未找到.env文件，将使用默认配置${NC}"
    echo -e "${BLUE}您可以创建.env文件来配置数据库连接等参数${NC}"
fi

# 检查app.py文件
if [ ! -f "app.py" ]; then
    echo -e "${RED}错误: 未找到app.py文件${NC}"
    exit 1
fi

# 启动应用
echo -e "${BLUE}==========================================${NC}"
echo -e "${GREEN}启动应用...${NC}"
echo -e "${GREEN}访问地址: http://localhost:5000${NC}"
echo -e "${YELLOW}提示: 按 Ctrl+C 停止服务${NC}"
echo -e "${BLUE}==========================================${NC}"

# 启动应用并捕获可能的错误
python3 app.py > logs/app.log 2>&1 &
APP_PID=$!

# 等待应用启动
echo -e "${BLUE}等待应用启动...${NC}"
sleep 2

# 检查应用是否正常启动
if ps -p $APP_PID > /dev/null; then
    echo -e "${GREEN}✓ 应用已成功启动，进程ID: $APP_PID${NC}"
    echo -e "${BLUE}查看日志: tail -f logs/app.log${NC}"
    # 输出日志的前几行
    echo -e "${BLUE}最新日志:${NC}"
    tail -n 10 logs/app.log
else
    echo -e "${RED}错误: 应用启动失败${NC}"
    echo -e "${BLUE}查看错误日志:${NC}"
    cat logs/app.log
    exit 1
fi

# 提供如何停止应用的信息
echo -e "${BLUE}==========================================${NC}"
echo -e "${YELLOW}如需停止应用，请使用: kill $APP_PID${NC}"
echo -e "${BLUE}==========================================${NC}"

