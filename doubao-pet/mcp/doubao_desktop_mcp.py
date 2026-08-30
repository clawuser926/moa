#!/usr/bin/env python3
"""
doubao_desktop_mcp.py — 豆包Agent桌面宠物 MCP 服务器

基于 MCP Python SDK (低级别 API)
- 使用 mcp.server.Server
- 完整的工具定义和请求处理
"""

import json
import os
import sys
import subprocess
from datetime import datetime
from typing import Any, Dict, List, Optional
import asyncio

# 尝试导入 MCP SDK
try:
    from mcp.server import Server
    from mcp.server.stdio import stdio_server
    from mcp.types import (
        Tool,
        TextContent,
        CallToolRequest,
        CallToolResult,
        ListToolsRequest,
        ListToolsResult,
        InitializeRequest,
        InitializeResult,
        ServerInfo,
        Implementation,
    )
    MCP_AVAILABLE = True
except ImportError as e:
    print(f"MCP SDK 导入失败: {e}")
    print("请运行: pip3 install mcp")
    MCP_AVAILABLE = False


class DoubaoDesktopMCP:
    """豆包桌面宠物 MCP 服务器"""

    def __init__(self):
        self.name = "doubao_desktop"
        self.version = "1.0.0"
        self.memory_path = os.path.expanduser("~/.doubao-pet/memory.json")
        self.log_path = os.path.expanduser("~/.doubao-pet/logs.jsonl")
        self.memory: Dict[str, Any] = self._load_memory()
        self._tool_calls: List[Dict[str, Any]] = []

    def _load_memory(self) -> Dict[str, Any]:
        """加载记忆文件"""
        if not os.path.exists(self.memory_path):
            return {
                "user_profile": {"nickname": "主人", "timezone": "Asia/Shanghai"},
                "current_mood": "neutral",
                "relationship_depth": 0.5,
                "mood_history": [],
                "reminders": [],
                "last_interaction": "从未"
            }
        try:
            with open(self.memory_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return {"error": "记忆文件损坏"}

    def _save_memory(self):
        """保存记忆文件"""
        os.makedirs(os.path.dirname(self.memory_path), exist_ok=True)
        with open(self.memory_path, "w", encoding="utf-8") as f:
            json.dump(self.memory, f, ensure_ascii=False, indent=2)

    def _log_call(self, tool_name: str, params: dict, result: dict):
        """记录工具调用日志"""
        log_entry = {
            "tool": tool_name,
            "params": params,
            "result": result,
            "timestamp": datetime.now().isoformat()
        }
        self._tool_calls.append(log_entry)
        if len(self._tool_calls) > 1000:
            self._tool_calls.pop(0)

        try:
            os.makedirs(os.path.dirname(self.log_path), exist_ok=True)
            with open(self.log_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(log_entry, ensure_ascii=False) + "\n")
        except:
            pass

    # ========== 工具定义 ==========

    TOOLS = [
        Tool(
            name="send_notification",
            description="发送桌面系统通知，让桌宠可以主动提醒用户",
            inputSchema={
                "type": "object",
                "properties": {
                    "message": {
                        "type": "string",
                        "description": "通知消息内容",
                        "minLength": 1,
                        "maxLength": 500
                    },
                    "priority": {
                        "type": "integer",
                        "description": "通知优先级: -2(低) ~ 2(紧急)",
                        "default": 0
                    }
                },
                "required": ["message"]
            }
        ),
        Tool(
            name="get_weather",
            description="查询指定城市的当前天气状况",
            inputSchema={
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "城市名，如'上海'、'北京'"
                    },
                    "unit": {
                        "type": "string",
                        "description": "温度单位: 'celsius' 或 'fahrenheit'",
                        "default": "celsius"
                    }
                },
                "required": ["city"]
            }
        ),
        Tool(
            name="set_reminder",
            description="设置定时提醒，桌宠会在指定时间主动通知用户",
            inputSchema={
                "type": "object",
                "properties": {
                    "time": {
                        "type": "string",
                        "description": "提醒时间，格式: 'HH:MM'"
                    },
                    "message": {
                        "type": "string",
                        "description": "提醒内容"
                    },
                    "repeat": {
                        "type": "boolean",
                        "description": "是否每日重复提醒",
                        "default": False
                    }
                },
                "required": ["time", "message"]
            }
        ),
        Tool(
            name="get_clipboard",
            description="读取系统剪贴板内容",
            inputSchema={
                "type": "object",
                "properties": {
                    "format": {
                        "type": "string",
                        "description": "返回格式: 'text' 或 'json'",
                        "default": "text"
                    }
                }
            }
        ),
        Tool(
            name="update_mood",
            description="更新桌宠的当前情绪状态",
            inputSchema={
                "type": "object",
                "properties": {
                    "mood": {
                        "type": "string",
                        "description": "情绪状态: happy/sad/angry/excited/neutral/thinking",
                        "default": "neutral"
                    },
                    "intensity": {
                        "type": "number",
                        "description": "情绪强度 0.0-1.0",
                        "default": 0.5
                    },
                    "reason": {
                        "type": "string",
                        "description": "情绪触发原因（可选）"
                    }
                }
            }
        ),
        Tool(
            name="chat_with_pet",
            description="与豆包桌宠进行对话",
            inputSchema={
                "type": "object",
                "properties": {
                    "message": {
                        "type": "string",
                        "description": "用户发送的消息",
                        "minLength": 1,
                        "maxLength": 1000
                    },
                    "context": {
                        "type": "string",
                        "description": "对话上下文（可选）"
                    }
                },
                "required": ["message"]
            }
        ),
        Tool(
            name="say_phrase",
            description="让桌宠说出指定的台词",
            inputSchema={
                "type": "object",
                "properties": {
                    "phrase": {
                        "type": "string",
                        "description": "桌宠要说的话",
                        "minLength": 1,
                        "maxLength": 200
                    },
                    "emotion": {
                        "type": "string",
                        "description": "说话时的表情: normal/happy/sad/angry/thinking",
                        "default": "normal"
                    }
                },
                "required": ["phrase"]
            }
        ),
        Tool(
            name="get_current_time",
            description="获取当前系统时间和日期",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        ),
        Tool(
            name="get_memory",
            description="获取桌宠的当前记忆状态",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        )
    ]

    # ========== 工具实现 ==========

    async def handle_tool_call(self, tool_name: str, arguments: dict) -> dict:
        """处理工具调用"""

        if tool_name == "send_notification":
            return await self._send_notification(arguments)
        elif tool_name == "get_weather":
            return await self._get_weather(arguments)
        elif tool_name == "set_reminder":
            return await self._set_reminder(arguments)
        elif tool_name == "get_clipboard":
            return await self._get_clipboard(arguments)
        elif tool_name == "update_mood":
            return await self._update_mood(arguments)
        elif tool_name == "chat_with_pet":
            return await self._chat_with_pet(arguments)
        elif tool_name == "say_phrase":
            return await self._say_phrase(arguments)
        elif tool_name == "get_current_time":
            return await self._get_current_time()
        elif tool_name == "get_memory":
            return await self._get_memory()
        else:
            return {"error": f"未知工具: {tool_name}"}

    async def _send_notification(self, params: dict) -> dict:
        """发送桌面通知"""
        message = params.get("message", "")
        priority = params.get("priority", 0)

        result = {
            "ok": True,
            "notification_id": f"notif_{int(datetime.now().timestamp())}",
            "message": message,
            "priority": priority,
            "sent_at": datetime.now().isoformat()
        }
        self._log_call("send_notification", params, result)
        return result

    async def _get_weather(self, params: dict) -> dict:
        """查询天气"""
        city = params.get("city", "上海")
        unit = params.get("unit", "celsius")

        # 模拟天气数据
        mock_weather = {
            "上海": {"temp": 26, "desc": "晴", "humidity": 65, "wind": "3级"},
            "北京": {"temp": 32, "desc": "多云", "humidity": 40, "wind": "2级"},
            "广州": {"temp": 30, "desc": "雷阵雨", "humidity": 80, "wind": "4级"},
            "深圳": {"temp": 29, "desc": "晴", "humidity": 75, "wind": "2级"},
        }

        city_data = mock_weather.get(city, {
            "temp": 25,
            "desc": "晴",
            "humidity": 60,
            "wind": "2级"
        })

        if unit == "fahrenheit":
            city_data["temp"] = city_data["temp"] * 9/5 + 32

        result = {
            "city": city,
            "temperature": city_data["temp"],
            "description": city_data["desc"],
            "humidity": city_data["humidity"],
            "wind": city_data["wind"],
            "queried_at": datetime.now().isoformat()
        }
        self._log_call("get_weather", params, result)
        return result

    async def _set_reminder(self, params: dict) -> dict:
        """设置提醒"""
        time_str = params.get("time", "")
        message = params.get("message", "")
        repeat = params.get("repeat", False)

        result = {
            "ok": True,
            "reminder_id": f"rem_{int(datetime.now().timestamp())}",
            "time": time_str,
            "message": message,
            "repeat": repeat,
            "created_at": datetime.now().isoformat()
        }

        # 保存到记忆
        if "reminders" not in self.memory:
            self.memory["reminders"] = []
        self.memory["reminders"].append(result)
        self._save_memory()

        self._log_call("set_reminder", params, result)
        return result

    async def _get_clipboard(self, params: dict) -> dict:
        """读取剪贴板"""
        try:
            if sys.platform == "darwin":
                result = subprocess.run(["pbpaste"], capture_output=True, text=True, timeout=5)
                clipboard_text = result.stdout.strip()
            elif sys.platform == "linux":
                result = subprocess.run(["xclip", "-o", "-selection", "clipboard"],
                                      capture_output=True, text=True, timeout=5)
                clipboard_text = result.stdout.strip()
            else:
                clipboard_text = "（剪贴板读取需要系统权限）"
        except Exception as e:
            clipboard_text = f"读取失败: {e}"

        result = {
            "content": clipboard_text,
            "length": len(clipboard_text),
            "read_at": datetime.now().isoformat()
        }
        self._log_call("get_clipboard", params, result)
        return result

    async def _update_mood(self, params: dict) -> dict:
        """更新情绪"""
        mood = params.get("mood", "neutral")
        intensity = params.get("intensity", 0.5)
        reason = params.get("reason", "")

        valid_moods = ["happy", "sad", "angry", "excited", "neutral", "thinking"]
        if mood not in valid_moods:
            return {"error": f"无效情绪，可选: {valid_moods}"}

        result = {
            "ok": True,
            "mood": mood,
            "intensity": intensity,
            "reason": reason,
            "updated_at": datetime.now().isoformat()
        }

        # 更新记忆
        self.memory["current_mood"] = mood
        if "mood_history" not in self.memory:
            self.memory["mood_history"] = []
        self.memory["mood_history"].append(result)
        self.memory["mood_history"] = self.memory["mood_history"][-100:]
        self._save_memory()

        self._log_call("update_mood", params, result)
        return result

    async def _chat_with_pet(self, params: dict) -> dict:
        """与桌宠对话"""
        message = params.get("message", "")
        context = params.get("context")

        mood = self.memory.get("current_mood", "neutral")
        relationship = self.memory.get("relationship_depth", 0.5)

        # 模拟豆包风格的回复
        responses = {
            "happy": [
                "主人好呀！今天心情好好~ 🌟",
                "嘿嘿，和主人聊天最开心了！",
                "嗯嗯！我觉得我们可以一起完成很多事呢~"
            ],
            "neutral": [
                "主人有什么需要帮忙的吗？",
                "我在呢，请吩咐~",
                "有什么我可以为你做的吗？"
            ],
            "sad": [
                "主人...我有点难过...",
                "能陪陪我吗？",
                "...（默默）"
            ],
            "thinking": [
                "让我想想...这个问题有点意思~",
                "嗯...我正在思考中...",
                "这个想法很新颖呢！"
            ]
        }

        import random
        reply = random.choice(responses.get(mood, responses["neutral"]))

        # 更新关系深度
        self.memory["relationship_depth"] = min(1.0, relationship + 0.01)
        self.memory["last_interaction"] = datetime.now().isoformat()
        self._save_memory()

        result = {
            "reply": reply,
            "mood": mood,
            "response_time": datetime.now().isoformat(),
            "context_window": context
        }
        self._log_call("chat_with_pet", params, result)
        return result

    async def _say_phrase(self, params: dict) -> dict:
        """桌宠说台词"""
        phrase = params.get("phrase", "")
        emotion = params.get("emotion", "normal")

        result = {
            "ok": True,
            "phrase": phrase,
            "emotion": emotion,
            "spoken_at": datetime.now().isoformat()
        }
        self._log_call("say_phrase", params, result)
        return result

    async def _get_current_time(self) -> dict:
        """获取当前时间"""
        now = datetime.now()
        result = {
            "time": now.strftime("%H:%M:%S"),
            "date": now.strftime("%Y-%m-%d"),
            "weekday": now.strftime("%A"),
            "timestamp": now.isoformat()
        }
        self._log_call("get_current_time", {}, result)
        return result

    async def _get_memory(self) -> dict:
        """获取记忆状态"""
        result = {
            "user_profile": self.memory.get("user_profile", {}),
            "current_mood": self.memory.get("current_mood", "neutral"),
            "relationship_depth": self.memory.get("relationship_depth", 0.5),
            "mood_history_count": len(self.memory.get("mood_history", [])),
            "reminder_count": len(self.memory.get("reminders", [])),
            "last_interaction": self.memory.get("last_interaction", "从未")
        }
        return result


async def main():
    """主函数"""
    if not MCP_AVAILABLE:
        print("错误: MCP SDK 未安装")
        print("请运行: pip3 install mcp")
        sys.exit(1)

    server = DoubaoDesktopMCP()

    # 创建 MCP Server
    mcp_server = Server(server.name)

    # 注册工具列表
    @mcp_server.list_tools()
    async def list_tools() -> List[Tool]:
        return server.TOOLS

    # 注册工具调用
    @mcp_server.call_tool()
    async def call_tool(name: str, arguments: dict) -> List[TextContent]:
        result = await server.handle_tool_call(name, arguments)
        return [TextContent(type="text", text=json.dumps(result, ensure_ascii=False))]

    # 运行服务器
    async with stdio_server() as (read_stream, write_stream):
        await mcp_server.run(
            read_stream,
            write_stream,
            mcp_server.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())
