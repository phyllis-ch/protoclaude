import ollama
from llm.base import BaseClient
from llm.responses import Event, ToolCall
from config import LLM_MODEL

class OllamaClient(BaseClient):
    def __init__(self):
        self.model = LLM_MODEL

    def generate(self, messages, tools=None):
        stream = ollama.chat(
            model=self.model,
            messages=messages,
            tools=tools or [],
            think=False,
            stream=True,
            options={
                "num_predict": -1,
                # "num_ctx": 4096
            }
        )

        tool_calls = []

        for chunk in stream:
            message = chunk.message

            if message.content:
                yield Event(
                    type="content",
                    content=message.content
                )

            if message.tool_calls:
                for call in message.tool_calls:
                    tool_calls.append(
                        ToolCall(
                            id="",  # Ollama does not provide ID
                            name=call.function.name,
                            arguments=call.function.arguments
                        )
                    )

            if chunk.done:
                yield Event(
                    type="diagnostics",
                    diagnostics={
                        "done": chunk.done,
                        "done_reason": chunk.done_reason,
                        "total_duration": chunk.total_duration,
                        "load_duration": chunk.load_duration,
                        "prompt_eval_count": chunk.prompt_eval_count,
                        "prompt_eval_duration": chunk.prompt_eval_duration,
                        "eval_count": chunk.eval_count,
                        "eval_duration": chunk.eval_duration
                    }
                )

        if tool_calls:
            yield Event(
                type="tool_call",
                tool_calls=tool_calls
            )

        yield Event(type="done")
