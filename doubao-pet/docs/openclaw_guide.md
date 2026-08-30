# OpenClaw 技术解析

> 基于抖音视频：如何50秒一键部署OpenClaw，全自动赚钱
> 作者: 数字游牧人Samuel | 发布时间: 2026-03-13
> 视频数据: 13.4万赞 / 6.4万收藏 / 2.1万评论

---

## 一、项目概述

### 1.1 什么是 OpenClaw

OpenClaw（龙虾AI）是 2026 年最火爆的开源本地 AI Agent 框架：

| 属性 | 详情 |
|------|------|
| GitHub 星标 | 6.8万+（发布时） |
| 技术栈 | TypeScript + Node.js |
| 定位 | 本地部署的 AI Agent 执行平台 |
| 核心理念 | "说需求，让 AI 替你干活" |

### 1.2 为什么火

1. **本地部署**: 数据不离开本机，隐私安全
2. **一键部署**: `npm install -g openclaw@latest` + `openclaw onboard`
3. **多模型支持**: 智谱 GLM-4.7、DeepSeek、OpenClaw 中转站
4. **技能生态**: 插件化技能系统，可扩展浏览器自动化、代码执行等
5. **Web UI**: 浏览器直接交互，无需命令行

---

## 二、核心架构

```
┌─────────────────────────────────────────────────────────┐
│                    用户交互层                            │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐     │
│  │  Web UI     │  │  飞书/钉钉  │  │  QQ/微信    │     │
│  │  :3000      │  │  IM 通道    │  │  消息通道   │     │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘     │
└─────────┼────────────────┼────────────────┼────────────┘
          │                │                │
          ▼                ▼                ▼
┌─────────────────────────────────────────────────────────┐
│                    Gateway 服务层                        │
│  - 会话管理    - 技能调度    - 多 Agent 编排              │
│  - WebSocket 通信  (端口 3000)                           │
└────────────────────────┬────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────┐
│                    模型抽象层                            │
│  - 智谱 GLM-4.7（推荐）    - DeepSeek                  │
│  - OpenAI 兼容接口        - 自定义中转站               │
└────────────────────────┬────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────┐
│                    执行层                                │
│  - 文件系统操作    - 命令执行    - 浏览器自动化          │
│  - MCP 工具调用    - 多 Agent 协作                       │
└─────────────────────────────────────────────────────────┘
```

---

## 三、部署流程详解

### 3.1 环境准备

```bash
# 验证环境
node -v    # 需要 LTS 20.x 或 22.x
npm -v
git -v
```

### 3.2 一键安装

```bash
# 全局安装
npm install -g openclaw@latest

# 初始化守护进程（交互式向导）
openclaw onboard --install-daemon
```

### 3.3 配置步骤

执行 `onboard` 后，交互向导会引导配置：

| 步骤 | 配置项 | 说明 |
|------|--------|------|
| 1 | 风险确认 | 知晓 Agent 有本地文件读写和命令执行能力 |
| 2 | 启动模式 | 选择 `Quick Start` 自动推荐配置 |
| 3 | 模型提供商 | 选择 `ZhipuAI`（智谱） |
| 4 | API Key | 粘贴智谱 API Key（加密存储） |
| 5 | 技能安装 | 初始化阶段可跳过，后续 Web UI 加载 |
| 6 | 访问方式 | 自动打开 Web UI |

### 3.4 配置文件位置

```
~/.openclaw/
├── config.json      # 主配置文件
├── skills.json      # 技能列表
└── sessions/        # 会话记录
```

---

## 四、核心功能

### 4.1 技能系统（Skills）

OpenClaw 通过技能插件扩展能力：

| 技能类型 | 功能 | 用途 |
|---------|------|------|
| `filesystem` | 文件读写操作 | 文档处理、代码编辑 |
| `browser` | 浏览器自动化 | 网页抓取、表单填写 |
| `code-executor` | 代码执行 | Python/Node.js 脚本 |
| `search` | 网络搜索 | 信息检索 |
| `mcp-client` | MCP 工具调用 | 接入外部 MCP 服务器 |

### 4.2 多 Agent 编排

OpenClaw 支持多 Agent 协作：

```javascript
// 伪代码示例
const agents = {
  researcher: { role: "信息收集", tools: ["search", "browser"] },
  writer: { role: "内容创作", tools: ["filesystem", "code-executor"] },
  reviewer: { role: "质量审查", tools: ["filesystem"] }
};

// 任务分发
const result = await orchestrator.run({
  task: "写一篇技术文章",
  agents: [agents.researcher, agents.writer, agents.reviewer]
});
```

### 4.3 消息通道集成

支持对接企业 IM：

- 飞书（企业级首选）
- 钉钉
- QQ
- 微信（个人号）

---

## 五、与豆包桌宠的整合方案

### 5.1 架构对比

| 维度 | 豆包桌宠 | OpenClaw |
|------|---------|----------|
| 语言 | Python | TypeScript |
| 协议 | MCP stdio | 自研 Gateway |
| 工具 | 9个内置工具 | 插件化技能 |
| 记忆 | JSON 文件 | 会话持久化 |
| 模型 | 豆包 API | 多模型抽象 |

### 5.2 整合方案

**方案 A: OpenClaw 作为执行引擎**
```
豆包桌宠 (Python MCP)
    │
    │ MCP 工具调用
    ▼
OpenClaw Gateway (Node.js)
    │
    │ 技能执行
    ▼
本地文件系统 / 命令执行 / 浏览器
```

**方案 B: 双协议并存**
```
用户
  │
  ├─→ 豆包桌宠 (情感交互 + 记忆)
  │       │
  │       ▼
  │   MCP 工具调用
  │       │
  │       ▼
  │   OpenClaw (执行层)
  │
  └─→ 直接 OpenClaw Web UI
```

### 5.3 集成代码示例

```python
# doubao-pet/mcp/openclaw_bridge.py
import asyncio
import httpx
from mcp.server import Server

class OpenClawBridge:
    """豆包桌宠 → OpenClaw 的桥接器"""

    def __init__(self, gateway_url: str = "http://localhost:3000"):
        self.gateway_url = gateway_url

    async def execute_task(self, task: str, agent_name: str = "default") -> dict:
        """通过 OpenClaw Gateway 执行任务"""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.gateway_url}/api/v1/agents/{agent_name}/run",
                json={"task": task},
                timeout=30
            )
            return response.json()
```

---

## 六、常见问题

### Q1: Token 成本高怎么办？

> 评论区高频问题："token 烧的你怀疑人生"

**解决方案**:
1. 使用本地模型（Ollama + Llama 3）
2. 选择性价比高的 API（DeepSeek、智谱）
3. 设置 workspace 限制，避免无限循环调用

### Q2: 如何赚钱？

视频标题提到"全自动赚钱"，实际路径：
1. 搭建自动化内容生产 Agent
2. 对接 API 提供 AI 服务
3. 企业级部署（飞书集成）

### Q3: Windows 兼容吗？

支持，但建议以管理员身份运行 PowerShell，避免权限问题。

---

## 七、学习资源

- 掘金教程: https://juejin.cn/post/7616173301251964974
- CSDN 保姆级教程: https://blog.csdn.net/YouShouRenSheng/article/details/158457227
- 腾讯云实战指南: https://cloud.tencent.com/developer/article/2648011
- 知乎 30 分钟部署: https://zhuanlan.zhihu.com/p/2012285819348611756

---

*解析完成时间: 2026-08-30*
*来源: 抖音视频 https://v.douyin.com/BImm3co79mw/*
