from google.genai import types


def _normalize_parts(parts: list[dict]) -> list[dict]:
    if not isinstance(parts, list) or not parts:
        raise ValueError("Message must contain at least one part")

    normalized: list[dict] = []
    for part in parts:
        if not isinstance(part, dict) or "type" not in part:
            raise ValueError("Each part must be a dict with a 'type' key")

        part_type = part["type"]

        if part_type == "text":
            normalized.append({
                "type": "text",
                "text": part.get("text", ""),
            })
        elif part_type == "tool_call":
            item = {
                "type": "tool_call",
                "tool_call_id": part["tool_call_id"],
                "tool_name": part["tool_name"],
                "arguments": part.get("arguments") or {},
            }
            if part.get("thought_signature"):
                item["thought_signature"] = part["thought_signature"]
            normalized.append(item)
        elif part_type == "tool_result":
            normalized.append({
                "type": "tool_result",
                "tool_call_id": part["tool_call_id"],
                "tool_name": part["tool_name"],
                "output": part.get("output"),
                "is_error": bool(part.get("is_error", False)),
            })
        else:
            raise ValueError(f"Unsupported part type: {part_type}")

    return normalized


def _part_to_genai_part(part: dict) -> types.Part | None:
    part_type = part.get("type")

    if part_type == "text":
        text = part.get("text")
        return types.Part.from_text(text=text) if text else None

    if part_type == "tool_call":
        return types.Part(
            function_call=types.FunctionCall(
                id=part.get("tool_call_id"),
                name=part["tool_name"],
                args=part.get("arguments") or {},
            ),
            thought_signature=part.get("thought_signature"),
        )

    if part_type == "tool_result":
        output = part.get("output")
        response_payload = output if isinstance(output, dict) else {"result": output}
        return types.Part(
            function_response=types.FunctionResponse(
                id=part.get("tool_call_id"),
                name=part["tool_name"],
                response=response_payload,
            )
        )

    return None
