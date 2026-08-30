# 豆包Agent桌宠 — Agent 配置

> 基于 AAS `agent-creator` + `agent-orchestrator` 技能
> 创建时间: 2026-08-30

---

## Agent 定义

```yaml
name: doubao-desk-pet
description: 豆包Agent桌面宠物开发专家 — 负责设计个性化AI桌宠的架构、MCP集成、记忆系统和交互流程
tools: [Read, Grep, Glob, Bash]
model: agnes-2.5-flash
```

## 核心能力

### 1. Agent 架构设计
- 基于豆包/Doubao 的 Agent 框架选型
- 多 Agent 协作模式设计
- 状态管理和生命周期控制

### 2. MCP 工具开发
- 使用 FastMCP 框架构建服务器
- 定义工具输入输出模型
- 集成系统 API（通知、剪贴板、文件）

### 3. 记忆系统设计
- 短期记忆：对话上下文（最近 N 轮）
- 长期记忆：用户偏好、重要事件
- 情感记忆：情绪历史、关系深度

### 4. 交互流程设计
- 主动触发：定时提醒、环境感知
- 被动响应：对话、命令执行
- 多模态反馈：文本、表情、动画

---

## 项目结构

```
doubao-pet/
├── mcp/
│   └── doubao_desktop_mcp.py    # MCP 服务器主文件
├── agents/
│   ├── squad_config.py          # Agent Squad 配置
│   └── collaborate.py           # 多 Agent 协作框架
├── skills/
│   └── (自定义技能)
└── tutorial/
    ├── 01_mcp_basics.md         # MCP 基础教程
    └── 02_multi_agent_orchestration.md  # 多智能体教程
```

---

## 快速开始

### 1. 安装依赖
```bash
pip install mcp pydantic httpx
```

### 2. 运行 MCP 服务器
```bash
python doubao-pet/mcp/doubao_desktop_mcp.py
```

### 3. 配置 Claude Code
```json
// ~/.mcp.json
{
  "mcpServers": {
    "doubao_desktop": {
      "command": "python",
      "args": ["/path/to/doubao-pet/mcp/doubao_desktop_mcp.py"]
    }
  }
}
```

### 4. 启动 Agent 协作
```python
from agents.collaborate import AgentSquad

squad = AgentSquad()
results = asyncio.run(squad.run_full_pipeline("开发豆包桌宠"))
print(results)
```

---

## AAS 技能引用

| 技能 | 用途 |
|------|------|
| `agent-creator` | 创建 Agent 角色和persona |
| `mcp-builder` | 构建 MCP 服务器 |
| `agent-orchestrator` | 多 Agent 编排 |
| `agent-squad` | Agent 小组模板 |
| `tutorial-engineer` | 教程设计 |
| `lesson-generator` | 课程内容生成 |

---

*基于 AAS 技能库 v16.3.0*
