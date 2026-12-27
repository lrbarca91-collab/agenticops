import json
from agents.intent_router import classify_intent

from integrations.llm.client import ApertusClient
from agents.tool_registry import list_tools, execute_tool


class SystemAgent:
    def __init__(self):
        self.llm = ApertusClient()

    def run(self, user_request):
        available_tools = list_tools()

        # Try deterministic routing before asking the LLM.
        deterministic_tool = classify_intent(user_request)

        if deterministic_tool:
            result = execute_tool(deterministic_tool)
            return {
                "requested_tool": deterministic_tool,
                "arguments": {},
                "result": result
            }

        response_format = {
            "type": "json_schema",
            "json_schema": {
                "name": "tool_selection",
                "schema": {
                    "type": "object",
                    "properties": {
                        "tool": {
                            "type": "string",
                            "enum": list(available_tools.keys())
                        },
                        "arguments": {
                            "type": "object",
                            "properties": {},
                            "additionalProperties": False
                        }
                    },
                    "required": ["tool", "arguments"],
                    "additionalProperties": False
                }
            }
        }

        system_prompt = f"""
You are an Ubuntu system administration assistant.

Your task is to select the single most appropriate tool
from the available tools to answer the user's request.

Available tools:
{json.dumps(available_tools, indent=2)}

Rules:
- Only select tools from the available list.
- For RAM, available memory, memory usage or swap questions, select get_memory_usage.
- For CPU utilisation or system load questions, select get_cpu_usage.
- For disk space or filesystem capacity questions, select get_disk_usage.
- For operating system, hostname, kernel or hardware core information, select get_system_info.
- For running processes or processes using the most memory, select get_processes.
- Select the tool that directly answers the user's question.
- Never invent tool names or parameters.
- Do not request shell commands.
- Do not perform actions or invent results.
- Return exactly one JSON object.
- Do not include Markdown or explanations.

Required response format:
{{"tool": "tool_name", "arguments": {{}}}}
"""

        response = self.llm.chat(
            [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_request}
            ],
            temperature=0,
            max_tokens=120,
            response_format=response_format
        )

        try:
            request = json.loads(response)
        except json.JSONDecodeError as error:
            raise ValueError(
                f"Model returned invalid JSON: {response}"
            ) from error

        if not isinstance(request, dict):
            raise ValueError("Model response must be a JSON object.")

        if set(request) != {"tool", "arguments"}:
            raise ValueError("Model response has an invalid structure.")

        if not isinstance(request["tool"], str):
            raise ValueError("Tool name must be a string.")

        if not isinstance(request["arguments"], dict):
            raise ValueError("Tool arguments must be an object.")

        if request["tool"] not in available_tools:
            raise ValueError(
                f"Model requested an unavailable tool: {request['tool']}"
            )

        result = execute_tool(
            request["tool"],
            request["arguments"]
        )

        return {
            "requested_tool": request["tool"],
            "arguments": request["arguments"],
            "result": result
        }
