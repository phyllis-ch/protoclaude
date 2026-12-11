from dataclasses import dataclass, field
from typing import Any, Literal

@dataclass
class ToolCall:
    id: str
    name: str
    arguments: dict

@dataclass
class Event:
    type: Literal["content", "tool_call", "diagnostics", "done"]
    content: str = ""
    tool_calls: list[ToolCall] = field(default_factory=list)
    diagnostics: dict[str, Any] = field(default_factory=dict)
