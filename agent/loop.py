import json
import tools.registry as reg
from config import BUTLER_NAME, ENABLE_DIAGNOSTICS
from pathlib import Path
from datetime import datetime
from llm import create_client
from llm.responses import Event
from tools.definitions import tools
from security.permissions import check_permission
from security.audit import log_event

class Agent:
    def __init__(self):
        self.llm = create_client()
        self.name = BUTLER_NAME
        self.messages = [{
            'role': 'system',
            'content': f"""
            You are {self.name}, a General Purpose Assistant.
            When you don't need to use a tool, respond normally.
            You can interact with the filesystem, or search the web using tools.
            Only use the web when specifically required by the user.
            Never invent tool results.
            If a tool returns "Permission denied", stop the action and inform the user clearly.
            """
        }]

    def save_msg(self):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = Path(".past_conversations") / f"conversation-{timestamp}.json"
        path.parent.mkdir(parents=True, exist_ok=True)

        with path.open("w") as f:
            json.dump(self.messages, f, indent=4, ensure_ascii=False)

        return path

    def run(self, user_input):
        self.messages.append({
            "role": "user",
            "content": user_input
        })

        while True:
            print(f"\n{self.name}: ", end="", flush=True)

            content = ""
            tool_calls = []

            for event in self.llm.generate(self.messages, tools=tools):
                if event.type == "content":
                    content += event.content
                    print(event.content, end="", flush=True)

                elif event.type == "tool_call":
                    tool_calls.extend(event.tool_calls)

                elif event.type == "diagnostics":
                    if ENABLE_DIAGNOSTICS:
                        print("\n\n[Generation diagnostics]")
                        print(f"Done reason: {event.diagnostics["done_reason"]}")
                        print(f"Generated tokens: {event.diagnostics["eval_count"]}")
                        print(f"Prompt tokens: {event.diagnostics["prompt_eval_count"]}")
                        print(f"Generation duration: {event.diagnostics["eval_duration"]}")
                        print(f"Total duration: {event.diagnostics["total_duration"]}")

                elif event.type == "done":
                    break



            # stream = self.llm.generate(
            #     self.messages,
            #     tools=tools
            # )
            #
            # for chunk in stream:
            #     if chunk.done and ENABLE_DIAGNOSTICS:
            #         print("\n\n[Generation diagnostics]")
            #         print(f"Done reason: {chunk.done_reason}")
            #         print(f"Generated tokens: {chunk.eval_count}")
            #         print(f"Prompt tokens: {chunk.prompt_eval_count}")
            #         print(f"Generation duration: {chunk.eval_duration}")
            #         print(f"Total duration: {chunk.total_duration}")
            #
            #     message = chunk.message
            #
            #     if message.content:
            #         print(message.content, end="", flush=True)
            #         content += message.content
            #
            #     if message.tool_calls:
            #         tool_calls.extend(message.tool_calls)

            print()

            assistant_message = {
                "role": "assistant",
                "content": content
            }

            if tool_calls:
                # assistant_message["tool_calls"] = [
                #     call.model_dump(exclude_none=True) for call in tool_calls
                # ]
                pass

            self.messages.append(assistant_message)

            if not tool_calls:
                break

            for call in tool_calls:
                name = call.name
                args = call.arguments

                print(f"\n[Executing: {name}]")
                if check_permission(name, args):
                    try:
                        result = reg.execute_tool(name, args)
                        log_event("SUCCESS", f"Tool: {name}")

                    except Exception as e:
                        result = f"Tool execution failed: {e}"
                        log_event("FAILED", f"Tool: {name}, Error: {e}")
                else:
                    result = "Permission denied"

                self.messages.append({
                    "role": "tool",
                    "tool_name": name,
                    "content": str(result)
                })
