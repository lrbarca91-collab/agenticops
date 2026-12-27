from integrations.ubuntu import system


TOOLS = {
    "get_system_info": {
        "description": "Get operating system, kernel, hostname and CPU core information.",
        "function": system.get_system_info,
        "parameters": {}
    },
    "get_cpu_usage": {
        "description": "Get current CPU utilisation and system load averages.",
        "function": system.get_cpu_usage,
        "parameters": {}
    },
    "get_memory_usage": {
        "description": "Get RAM and swap utilisation.",
        "function": system.get_memory_usage,
        "parameters": {}
    },
    "get_disk_usage": {
        "description": "Get disk capacity and available space on the root filesystem.",
        "function": system.get_disk_usage,
        "parameters": {}
    },
    "get_processes": {
        "description": "List processes consuming the most memory. Accepts an optional limit.",
        "function": system.get_processes,
        "parameters": {
            "limit": {
                "type": "integer",
                "description": "Maximum number of processes to return."
            }
        }
    }
}


def list_tools():
    """Return tool names and descriptions for the agent."""
    return {
        name: {
            "description": tool["description"],
            "parameters": tool["parameters"]
        }
        for name, tool in TOOLS.items()
    }


def execute_tool(name, arguments=None):
    """Execute an explicitly registered tool."""
    if name not in TOOLS:
        raise ValueError(f"Unknown tool: {name}")

    arguments = arguments or {}
    allowed_parameters = set(TOOLS[name]["parameters"])

    unexpected = set(arguments) - allowed_parameters

    if unexpected:
        raise ValueError(f"Unexpected arguments: {unexpected}")

    return TOOLS[name]["function"](**arguments)
