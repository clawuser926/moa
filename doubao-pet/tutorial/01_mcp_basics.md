# MCP 桌宠开发教程

> 基于 AAS `mcp-builder` + `tutorial-engineer` 技能
> 目标：从零构建豆包Agent桌面宠物

---

## 课程概述

本课程将带你掌握：
1. **MCP 服务器开发** — 使用 FastMCP 框架构建工具
2. **记忆系统设计** — 持久化用户数据和对话历史
3. **多轮对话实现** — 让桌宠"记住"用户
4. **系统集成** — 连接桌面环境（剪贴板、通知、天气）

**前置知识**: Python 基础、异步编程概念
**预计时长**: 45 分钟

---

## 第一课：MCP 基础概念

### 什么是 MCP？

**MCP (Model Context Protocol)** 是 AI 模型与外部工具通信的标准协议。

```
┌─────────────┐     MCP 协议      ┌─────────────┐
│   AI Agent  │ ←──────────────→ │  MCP Server │
│  (Claude等) │                  │  (你的工具) │
└─────────────┘                  └─────────────┘
```

**为什么需要 MCP？**
- 统一的工具调用接口
- 安全的沙箱环境
- 跨平台兼容

### 核心组件

| 组件 | 说明 | 类比 |
|------|------|------|
| **Server** | 提供工具的进程 | 商店 |
| **Tools** | 可被调用的函数 | 商品 |
| **Resources** | 可被读取的数据 | 商品目录 |
| **Prompts** | 预定义的对话模板 | 菜单套餐 |

---

## 第二课：搭建 MCP 服务器

### 步骤1：安装依赖

```bash
pip install mcp pydantic httpx
```

### 步骤2：创建基础服务器

```python
from mcp.server.fastmcp import FastMCP

# 初始化服务器
mcp = FastMCP("doubao_desktop")

# 定义工具
@mcp.tool(name="hello")
async def hello(name: str) -> str:
    """向用户打招呼"""
    return f"你好, {name}!"

if __name__ == "__main__":
    mcp.run()
```

### 步骤3：运行并测试

```bash
python doubao_desktop_mcp.py
```

**验证**: 在 Claude Code 中查看可用工具列表

---

## 第三课：记忆系统设计

### 记忆类型

```
短期记忆
├── 对话上下文（最近5轮）
├── 当前任务状态
└── 即时情绪变化

长期记忆
├── 用户偏好（昵称、习惯）
├── 重要事件（生日、纪念日）
└── 关系深度（互动次数加权）

情感记忆
├── 情绪历史曲线
├── 触发事件记录
└── 关系进展标记
```

### 实现代码

```python
import json
import os
from datetime import datetime

class MemorySystem:
    def __init__(self, path: str = "~/.doubao-pet/memory.json"):
        self.path = os.path.expanduser(path)
        self.data = self._load()
    
    def _load(self) -> dict:
        if not os.path.exists(self.path):
            return self._default()
        try:
            with open(self.path, "r") as f:
                return json.load(f)
        except:
            return self._default()
    
    def _default(self) -> dict:
        return {
            "user_profile": {"nickname": "主人", "timezone": "Asia/Shanghai"},
            "short_term": {"conversation_history": []},
            "long_term": {
                "preferences": {},
                "events": [],
                "relationship_depth": 0.5
            },
            "mood_history": []
        }
    
    def save(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        with open(self.path, "w") as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)
    
    def add_conversation(self, user_msg: str, pet_reply: str):
        """添加对话记录"""
        entry = {
            "time": datetime.now().isoformat(),
            "user": user_msg,
            "pet": pet_reply
        }
        self.data["short_term"]["conversation_history"].append(entry)
        # 只保留最近20条
        self.data["short_term"]["conversation_history"] = self.data["short_term"]["conversation_history"][-20:]
        self._update_relationship()
        self.save()
    
    def _update_relationship(self):
        """根据对话更新关系深度"""
        history = self.data["short_term"]["conversation_history"]
        if len(history) > 0:
            self.data["long_term"]["relationship_depth"] = min(1.0, 
                self.data["long_term"]["relationship_depth"] + 0.01)
```

---

## 第四课：实现核心工具

### 工具1：发送桌面通知

```python
import subprocess
import sys

@mcp.tool(name="send_notification")
async def send_notification(message: str, priority: int = 0) -> str:
    """发送桌面系统通知"""
    if sys.platform == "darwin":
        # macOS
        subprocess.run([
            "osascript", "-e",
            f'display notification "{message}" with title "桌宠提醒"'
        ], capture_output=True)
    elif sys.platform == "linux":
        # Linux
        subprocess.run(["notify-send", "桌宠提醒", message])
    
    return f"通知已发送: {message}"
```

### 工具2：查询天气

```python
import httpx

@mcp.tool(name="get_weather")
async def get_weather(city: str) -> str:
    """查询天气（使用免费API）"""
    # 实际项目应使用真实API
    mock_data = {
        "上海": {"temp": 26, "desc": "晴"},
        "北京": {"temp": 32, "desc": "多云"}
    }
    return json.dumps(mock_data.get(city, {"temp": 25, "desc": "晴"}), ensure_ascii=False)
```

### 工具3：与桌宠对话

```python
@mcp.tool(name="chat_with_pet")
async def chat_with_pet(message: str, context: str = None) -> str:
    """与桌宠对话"""
    memory = MemorySystem()
    
    # 简单的情感响应逻辑
    responses = {
        "happy": ["主人好开心！", "嘿嘿~"],
        "neutral": ["我在呢，主人有什么需要？", "请吩咐~"],
        "sad": ["主人...我有点难过...", "能陪陪我吗？"]
    }
    
    # 根据上下文选择回复
    reply = random.choice(responses["neutral"])
    
    # 保存对话
    memory.add_conversation(message, reply)
    
    return reply
```

---

## 第五课：测试与调试

### 测试 MCP 服务器

```bash
# 运行服务器
python doubao_desktop_mcp.py

# 在另一个终端测试
echo '{"jsonrpc":"2.0","method":"tools/list","id":1}' | nc localhost 8000
```

### Claude Code 集成

在 `~/.mcp.json` 中配置：

```json
{
  "mcpServers": {
    "doubao_desktop": {
      "command": "python",
      "args": ["/path/to/doubao_desktop_mcp.py"]
    }
  }
}
```

重启 Claude Code 后，工具将自动可用。

---

## 第六课：进阶优化

### 情绪系统

```python
class MoodSystem:
    def __init__(self):
        self.current_mood = "neutral"
        self.mood_score = 0.5
    
    def update(self, trigger: str, intensity: float):
        """根据触发事件更新情绪"""
        mood_map = {
            "praise": ("happy", 0.2),
            "insult": ("sad", -0.3),
            "question": ("thinking", 0.1)
        }
        
        new_mood, delta = mood_map.get(trigger, ("neutral", 0))
        self.mood_score = max(0, min(1, self.mood_score + delta))
        
        if self.mood_score > 0.7:
            self.current_mood = "happy"
        elif self.mood_score < 0.3:
            self.current_mood = "sad"
        else:
            self.current_mood = "neutral"
```

### 主动交互

```python
import asyncio
from datetime import datetime, time

class ActiveInteraction:
    def __init__(self, memory: MemorySystem):
        self.memory = memory
    
    async def check_reminders(self):
        """定期检查提醒"""
        now = datetime.now()
        reminders = self.memory.data.get("reminders", [])
        
        for reminder in reminders:
            if reminder["time"] == now.strftime("%H:%M"):
                await send_notification(reminder["message"])
```

---

## 课后测验

**Q1**: MCP 中的 "Tools" 对应什么？
- A. 可被AI调用的函数
- B. 数据存储
- C. 用户界面
- D. 网络协议

**Q2**: 记忆系统应该存储哪些内容？
- A. 只存储对话历史
- B. 用户偏好、事件、情绪历史
- C. 只存储情绪数据
- D. 不需要存储任何内容

**Q3**: 如何测试 MCP 服务器？
- A. 直接运行 Python 脚本
- B. 发送 JSON-RPC 请求
- C. 在浏览器中打开
- D. 以上都可以

**答案**: Q1-A, Q2-B, Q3-B

---

## 扩展阅读

- [MCP 官方文档](https://modelcontextprotocol.io)
- [FastMCP GitHub](https://github.com/modelcontextprotocol/python-sdk)
- [AAS mcp-builder 技能](https://github.com/sickn33/agentic-awesome-skills)

---

*教程版本: v1.0*
*作者: 基于 AAS tutorial-engineer + lesson-generator*
