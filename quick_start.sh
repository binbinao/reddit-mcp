#!/bin/bash

# Reddit MCP服务器 - 快速启动脚本

set -e  # 遇到错误立即退出

echo "=========================================="
echo "  Reddit MCP Server - 快速启动"
echo "=========================================="
echo ""

# 检查Python版本
echo "🔍 检查Python版本..."
if ! command -v python3 &> /dev/null; then
    echo "❌ 错误: 未找到Python3，请先安装Python 3.11或更高版本"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | awk '{print $2}')
echo "✅ Python版本: $PYTHON_VERSION"
echo ""

# 检查是否存在虚拟环境
if [ ! -d ".venv" ]; then
    echo "📦 创建虚拟环境..."
    python3 -m venv .venv
    echo "✅ 虚拟环境创建成功"
else
    echo "✅ 虚拟环境已存在"
fi
echo ""

# 激活虚拟环境
echo "🔌 激活虚拟环境..."
source .venv/bin/activate
echo "✅ 虚拟环境已激活"
echo ""

# 安装依赖
echo "📥 安装依赖..."
pip install -q -r requirements.txt
echo "✅ 依赖安装完成"
echo ""

# 检查.env文件
if [ ! -f ".env" ]; then
    echo "⚠️  警告: 未找到.env文件"
    echo ""
    echo "请按照以下步骤配置Reddit API凭证："
    echo "1. 复制环境变量模板: cp .env.example .env"
    echo "2. 编辑.env文件，填入你的Reddit凭证"
    echo "3. 重新运行此脚本"
    echo ""
    echo "详细配置指南请查看: docs/SETUP_GUIDE.md"
    exit 1
fi

echo "✅ .env配置文件已找到"
echo ""

# 运行连接测试
echo "🧪 测试Reddit API连接..."
if python src/reddit_mcp/test_connection.py; then
    echo ""
    echo "=========================================="
    echo "  ✅ 所有检查通过！"
    echo "=========================================="
    echo ""
    echo "下一步："
    echo "1. 运行示例: python examples/basic_usage.py"
    echo "2. 在MCP客户端中配置服务器"
    echo "3. 查看 docs/SETUP_GUIDE.md 了解详细配置"
    echo ""
else
    echo ""
    echo "❌ 连接测试失败，请检查你的配置"
    echo "查看 docs/SETUP_GUIDE.md 获取故障排除指南"
    exit 1
fi
