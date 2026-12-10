from dataclasses import dataclass, field
from typing import Any, Literal

@dataclass
class ToolCall:
    name: str
    arguments: dict

@dataclass
class Event:
    type: Literal["content", "tool_call", "done"]
    content: str = ""
    tool_calls: list[ToolCall] = field(default_factory=list)
