import re


INTENT_PATTERNS = {
    "get_processes": [
        r"\bprocess(es)?\b",
        r"\brunning programs\b",
        r"\bapplications? running\b",
    ],
    "get_cpu_usage": [
        r"\bcpu\b.*\b(load|usage|utilisation|utilization|busy|overloaded)\b",
        r"\bprocessor\b.*\b(load|usage|utilisation|utilization|busy|overloaded)\b",
        r"\b(heavy|high|current)\s+(cpu|processor)\s+load\b",
        r"\bsystem load\b",
    ],
    "get_memory_usage": [
        r"\bram\b",
        r"\bmemory\b",
        r"\bswap\b",
    ],
    "get_disk_usage": [
        r"\bdisk\b",
        r"\bstorage space\b",
        r"\bfilesystem\b",
        r"\bfile system\b",
    ],
    "get_system_info": [
        r"\bhostname\b",
        r"\boperating system\b",
        r"\bkernel version\b",
        r"\bphysical cores\b",
        r"\blogical cores\b",
        r"\bsystem specifications\b",
    ],
}


def classify_intent(user_request):
    request = user_request.lower()

    for tool, patterns in INTENT_PATTERNS.items():
        for pattern in patterns:
            if re.search(pattern, request):
                return tool

    return None
