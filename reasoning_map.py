# LiteLLM v1.111.0 pre-call hook: map reasoning_effort for qwen4 aliases only.
# qwen4-35b-a3b-nvfp4 (currently commented out; backends stopped 2026-12-05):
#   none -> off, minimal -> low, medium -> high, max -> xhigh
# xhigh, high, low, and off pass through unchanged.
# default, opencode, backup, and GLM-5.3-Flash are not mapped.

from litellm.integrations.custom_logger import CustomLogger

QWEN4_ALIASES = {
    "qwen4-35b-a3b-nvfp4",
}
QWEN4_MODEL_ID = "qwen4-35b-a3b-nvfp4"
EFFORT_MAP = {
    "none": "off",
    "minimal": "low",
    "medium": "high",
    "max": "xhigh",
}


def _is_qwen4(data: dict) -> bool:
    model = str(data.get("model") or "")
    metadata = data.get("metadata") or {}
    group = str(metadata.get("model_group") or "")
    names = {model, group, model.split("/")[-1], group.split("/")[-1]}
    if names & QWEN4_ALIASES:
        return True
    return any(QWEN4_MODEL_ID in n for n in names)


def _map_effort(value):
    if isinstance(value, str):
        return EFFORT_MAP.get(value.lower(), value)
    if isinstance(value, dict) and "effort" in value:
        effort = value.get("effort")
        if isinstance(effort, str) and effort.lower() in EFFORT_MAP:
            return {**value, "effort": EFFORT_MAP[effort.lower()]}
    return value


def _apply_map(data: dict) -> dict:
    if "reasoning_effort" in data:
        data["reasoning_effort"] = _map_effort(data["reasoning_effort"])
    optional = data.get("optional_params")
    if isinstance(optional, dict) and "reasoning_effort" in optional:
        optional["reasoning_effort"] = _map_effort(optional["reasoning_effort"])
    extra = data.get("extra_body")
    if isinstance(extra, dict) and "reasoning_effort" in extra:
        extra["reasoning_effort"] = _map_effort(extra["reasoning_effort"])
    reasoning = data.get("reasoning")
    if isinstance(reasoning, dict) and "effort" in reasoning:
        reasoning["effort"] = _map_effort(reasoning["effort"])
    return data


class Qwen4ReasoningMap(CustomLogger):
    async def async_pre_call_hook(self, user_api_key_dict, cache, data, call_type):
        if not isinstance(data, dict):
            return data
        if call_type not in {"completion", "acompletion"}:
            return data
        if _is_qwen4(data):
            return _apply_map(data)
        return data


proxy_handler_instance = Qwen4ReasoningMap()
