# 多智能体编排实战

> 基于 AAS `agent-orchestrator` + `agent-squad` 技能
> 场景：豆包桌宠开发团队协作

---

## 一、多智能体架构

### 架构设计

```
                    ┌─────────────────────┐
                    │   主控 Agent        │
                    │  (agent-orchestrator)│
                    │   任务分发/聚合      │
                    └──────────┬──────────┘
                               │
        ┌──────────────────────┼──────────────────────┐
        │                      │                      │
        ▼                      ▼                      ▼
┌───────────────┐      ┌───────────────┐      ┌───────────────┐
│  Agent A      │      │  Agent B      │      │  Agent C      │
│  角色设计师   │      │  MCP 开发者   │      │  教程编写者   │
│  (creator)    │      │  (mcp-builder)│      │  (tutorial)   │
└───────────────┘      └───────────────┘      └───────────────┘
        │                      │                      │
        └──────────────────────┼──────────────────────┘
                               ▼
                    ┌─────────────────────┐
                    │   结果聚合          │
                    │   (整合输出)        │
                    └─────────────────────┘
```

### Agent Squad 角色矩阵

| 角色 | 职责 | 对应 AAS 技能 |
|------|------|--------------|
| **Alex (架构师)** | 设计 Agent 整体架构 | `agent-creator` |
| **Aria (设计师)** | UI/UX 设计、视觉风格 | `design-it` |
| **Dep (部署)** | MCP 服务器部署、配置 | `mcp-builder` |
| **Luna (数据)** | 记忆系统、数据存储 | `agent-memory` |
| **Mason (工程)** | 代码实现、调试 | `super-code` |
| **Max (产品)** | 产品需求、用户体验 | `product-manager` |
| **Quinn (质量)** | 测试、代码审查 | `agent-evaluation` |
| **Rex (运维)** | 监控、日志、告警 | `infra-ops` |

---

## 二、使用 Agent Squad

### 1. 加载 Squad 配置

```python
# agents/squad_config.py
from typing import Dict, List
from dataclasses import dataclass

@dataclass
class AgentRole:
    name: str
    skill: str
    tools: List[str]
    responsibilities: List[str]

SQUAD_ROLES: Dict[str, AgentRole] = {
    "alex": AgentRole(
        name="Alex",
        skill="agent-creator",
        tools=["Read", "Write", "Edit"],
        responsibilities=["架构设计", "角色定义", "能力边界"]
    ),
    "aria": AgentRole(
        name="Aria",
        skill="design-it",
        tools=["Read", "WebFetch"],
        responsibilities=["视觉设计", "交互流程", "用户研究"]
    ),
    "dep": AgentRole(
        name="Dep",
        skill="mcp-builder",
        tools=["Bash", "Read", "Write"],
        responsibilities=["MCP服务器", "工具开发", "配置管理"]
    ),
    "luna": AgentRole(
        name="Luna",
        skill="agent-memory",
        tools=["Read", "Write", "Grep"],
        responsibilities=["记忆系统", "数据持久化", "检索优化"]
    ),
    "mason": AgentRole(
        name="Mason",
        skill="super-code",
        tools=["Read", "Write", "Edit", "Bash"],
        responsibilities=["代码实现", "调试修复", "性能优化"]
    ),
    "max": AgentRole(
        name="Max",
        skill="product-manager",
        tools=["Read", "WebSearch"],
        responsibilities=["需求分析", "优先级排序", "验收标准"]
    ),
    "quinn": AgentRole(
        name="Quinn",
        skill="agent-evaluation",
        tools=["Read", "Grep"],
        responsibilities=["代码审查", "质量测试", "风险评估"]
    ),
    "rex": AgentRole(
        name="Rex",
        skill="infra-ops",
        tools=["Bash", "Read"],
        responsibilities=["部署运维", "监控告警", "日志分析"]
    )
}
```

### 2. 启动 Agent 协作

```python
# agents/collaborate.py
import asyncio
from agents.squad_config import SQUAD_ROLES

class AgentSquad:
    def __init__(self):
        self.agents = {name: role for name, role in SQUAD_ROLES.items()}
        self.results = {}
    
    async def dispatch_task(self, agent_name: str, task: str) -> dict:
        """向指定 Agent 派发任务"""
        agent = self.agents.get(agent_name)
        if not agent:
            return {"error": f"Agent {agent_name} not found"}
        
        # 实际调用 Agent（通过 Agent 工具或 subprocess）
        result = await self._run_agent(agent_name, agent.skill, task)
        self.results[agent_name] = result
        return result
    
    async def _run_agent(self, name: str, skill: str, task: str) -> dict:
        """运行单个 Agent"""
        # 这里是简化的示意，实际应使用 Agent 工具
        return {
            "agent": name,
            "skill": skill,
            "task": task,
            "status": "completed",
            "output": f"{name} 完成了任务"
        }
    
    async def run_full_pipeline(self, initial_task: str):
        """完整的多 Agent 协作流程"""
        # 1. Alex 设计架构
        await self.dispatch_task("alex", "设计豆包桌宠的 Agent 架构")
        
        # 2. Dep 开发 MCP
        await self.dispatch_task("dep", "基于架构开发 MCP 服务器")
        
        # 3. Luna 设计记忆系统
        await self.dispatch_task("luna", "设计持久化记忆系统")
        
        # 4. Mason 实现代码
        await self.dispatch_task("mason", "实现核心功能代码")
        
        # 5. Quinn 审查质量
        await self.dispatch_task("quinn", "审查代码质量和安全性")
        
        # 6. 汇总结果
        return self._aggregate_results()
    
    def _aggregate_results(self) -> dict:
        """聚合所有 Agent 的输出"""
        return {
            "status": "completed",
            "agents_involved": list(self.results.keys()),
            "outputs": self.results
        }
```

---

## 三、多智能体协作模式

### 模式1：串行流水线

```
用户请求 → Agent A → Agent B → Agent C → 输出
```

**适用场景**：任务有明确的先后依赖关系

**示例**：
```
设计需求 → 架构设计 → 代码实现 → 测试验证
   ↓           ↓           ↓           ↓
  Max       Alex       Mason       Quinn
```

### 模式2：并行执行

```
                ┌→ Agent A →─┐
用户请求 ───────┤             ├→ 输出
                └→ Agent B →─┘
```

**适用场景**：多个独立任务可同时处理

**示例**：
```
生成内容 → ┌→ Writer Agent ──┐
           │                  ├→ 整合输出
           └→ Formatter Agent ┘
```

### 模式3：树状分发

```
                ┌→ SubAgent A1 ──┐
                │                ├→ SubAgent A ──┐
Agent Root ────┤                │               ├→ 输出
                │                └→ SubAgent A2 ─┘
                └→ SubAgent B ────────┘
```

**适用场景**：复杂任务需要多级分解

### 模式4：循环迭代

```
Agent A → Agent B → Agent A (反馈) → Agent B → ... → 收敛
```

**适用场景**：需要多轮优化的任务

**示例**：
```
草稿 → 审查 → 修改 → 审查 → ... → 定稿
  ↓       ↓       ↓       ↓
Writer  Quinn  Mason  Quinn
```

---

## 四、实战：豆包桌宠开发协作

### 阶段1：需求分析（Max）

```python
# 任务：分析豆包桌宠需求
async def analyze_requirements():
    return {
        "core_features": [
            "桌面图标显示",
            "主动提醒功能",
            "对话交互",
            "记忆持久化"
        ],
        "user_scenarios": [
            "用户打开电脑，桌宠主动问候",
            "定时提醒喝水/休息",
            "复制内容时桌宠识别并评论",
            "对话中建立情感连接"
        ],
        "priority": {
            "P0": ["对话交互", "记忆持久化"],
            "P1": ["主动提醒", "桌面图标"],
            "P2": ["表情动画", "语音合成"]
        }
    }
```

### 阶段2：架构设计（Alex）

```python
# 任务：设计 Agent 架构
async def design_architecture():
    return {
        "agent_layers": {
            "presentation": ["桌面图标", "表情显示"],
            "memory": ["短期对话", "长期偏好", "情感历史"],
            "tools": ["MCP 工具集"],
            "orchestration": ["任务分发", "上下文管理"]
        },
        "tech_stack": {
            "backend": "Python + FastMCP",
            "memory": "JSON 文件",
            "ui": "Electron (可选)",
            "ai_model": "豆包/Doubao API"
        }
    }
```

### 阶段3：MCP 开发（Dep）

```python
# 任务：开发 MCP 服务器
async def develop_mcp():
    return {
        "tools": [
            "send_notification",
            "get_weather",
            "set_reminder",
            "get_clipboard",
            "update_mood",
            "chat_with_pet"
        ],
        "config": {
            "server_name": "doubao_desktop",
            "transport": "stdio",
            "memory_path": "~/.doubao-pet/memory.json"
        }
    }
```

### 阶段4：记忆系统（Luna）

```python
# 任务：设计记忆系统
async def design_memory():
    return {
        "memory_types": {
            "short_term": {
                "storage": "内存",
                "ttl": "1小时",
                "content": "对话上下文"
            },
            "long_term": {
                "storage": "JSON 文件",
                "ttl": "永久",
                "content": "用户偏好、事件"
            },
            "emotional": {
                "storage": "JSON 文件",
                "ttl": "永久",
                "content": "情绪历史曲线"
            }
        },
        "update_strategy": "写入即更新，定期压缩"
    }
```

### 阶段5：代码实现（Mason）

```python
# 任务：实现核心代码
async def implement_code():
    return {
        "files": [
            "mcp/doubao_desktop_mcp.py",
            "agents/memory_system.py",
            "agents/conversation_engine.py",
            "agents/mood_tracker.py"
        ],
        "test_cases": [
            "test_mcp_tools.py",
            "test_memory_persistence.py",
            "test_conversation_flow.py"
        ]
    }
```

### 阶段6：质量审查（Quinn）

```python
# 任务：代码审查
async def review_code():
    return {
        "security_checks": [
            "输入验证",
            "路径遍历防护",
            "敏感信息过滤"
        ],
        "quality_checks": [
            "代码风格",
            "错误处理",
            "文档完整性"
        ],
        "recommendations": [
            "添加单元测试覆盖率",
            "增加集成测试",
            "完善错误日志"
        ]
    }
```

---

## 五、Agent 编排最佳实践

### 实践1：明确边界

```python
# 每个 Agent 只负责一个领域
# ✅ 好的设计
agent_memory: 只处理记忆读写
agent_conversation: 只处理对话逻辑
agent_tools: 只封装 MCP 工具

# ❌ 不好的设计
agent_super: 什么都管（职责不清）
```

### 实践2：标准化接口

```python
# 定义统一的 Agent 接口
from typing import Protocol, Any

class AgentProtocol(Protocol):
    async def execute(self, task: str, context: dict) -> dict:
        """执行任务，返回结果"""
        ...
    
    async def get_status(self) -> str:
        """获取 Agent 状态"""
        ...
```

### 实践3：错误隔离

```python
# 单个 Agent 失败不影响整体
async def safe_execute(agent: AgentProtocol, task: str):
    try:
        return await agent.execute(task, {})
    except Exception as e:
        return {
            "error": str(e),
            "agent": agent.__class__.__name__,
            "fallback": True
        }
```

### 实践4：可观测性

```python
# 记录每个 Agent 的执行日志
import logging

logger = logging.getLogger("agent_orchestrator")

async def execute_with_logging(agent, task):
    logger.info(f"Dispatching task to {agent.name}: {task}")
    result = await agent.execute(task, {})
    logger.info(f"Agent {agent.name} completed: {result.get('status')}")
    return result
```

---

## 六、课后测验

**Q1**: 多智能体协作的三种主要模式是什么？
- A. 串行、并行、树状
- B. 简单、复杂、超级
- C. 快速、慢速、匀速
- D. 自动、手动、半自动

**Q2**: Agent Squad 中谁负责 MCP 服务器开发？
- A. Alex (架构师)
- B. Aria (设计师)
- C. Dep (部署)
- D. Luna (数据)

**Q3**: 错误隔离的最佳实践是什么？
- A. 所有 Agent 共享同一个异常处理器
- B. 单个 Agent 失败应不影响整体流程
- C. 一个 Agent 失败就停止所有 Agent
- D. 不需要错误处理

**答案**: Q1-A, Q2-C, Q3-B

---

## 七、扩展资源

- [AAS agent-orchestrator 技能](https://github.com/sickn33/agentic-awesome-skills)
- [AAS agent-squad 模板](https://github.com/sickn33/agentic-awesome-skills)
- [多智能体设计模式](https://arxiv.org/abs/2309.07870)

---

*教程版本: v1.0*
*作者: 基于 AAS agent-orchestrator + agent-squad + multi-agent-patterns*
