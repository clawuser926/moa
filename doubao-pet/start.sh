#!/bin/bash
# doubao-pet 快速启动脚本

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MCP_SCRIPT="$SCRIPT_DIR/mcp/doubao_desktop_mcp.py"
MEMORY_DIR="$HOME/.doubao-pet"

echo "================================"
echo "  豆包Agent桌宠 启动器"
echo "================================"
echo ""

# 检查 Python
if ! command -v python3 &> /dev/null; then
    echo "❌ 错误: 未找到 python3"
    exit 1
fi

# 检查 MCP SDK
if ! python3 -c "import mcp" 2>/dev/null; then
    echo "📦 正在安装 MCP SDK..."
    pip3 install mcp pydantic -q
fi

# 创建记忆目录
mkdir -p "$MEMORY_DIR"
echo "✅ 记忆目录: $MEMORY_DIR"

# 检查 MCP 服务器文件
if [ ! -f "$MCP_SCRIPT" ]; then
    echo "❌ 错误: MCP 服务器文件不存在: $MCP_SCRIPT"
    exit 1
fi

echo ""
echo "🚀 启动 MCP 服务器..."
echo "   服务器: doubao_desktop"
echo "   工具数: 9"
echo ""
echo "按 Ctrl+C 停止服务器"
echo ""

# 运行 MCP 服务器
exec python3 "$MCP_SCRIPT"
