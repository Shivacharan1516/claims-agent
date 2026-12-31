import json


def to_plain(obj):
    """Turn an SDK object into a dictionary that JSON can save."""
    return obj.model_dump(mode="json", exclude_unset=True)


def save_chat(chat, path):
    """Save the conversation to a JSON file."""
    text = json.dumps(chat, indent=2, default=to_plain)
    path.write_text(text, encoding="utf-8")


def load_chat(path):
    """Load a saved conversation, or start a new one."""
    if not path.exists():
        return []
    return remove_thinking(json.loads(path.read_text(encoding="utf-8")))


def remove_thinking(chat):
    """Drop saved thinking blocks: they stop being valid if the prompt or tools change."""
    for message in chat:
        if isinstance(message["content"], list):
            message["content"] = [
                block
                for block in message["content"]
                if block["type"] not in ("thinking", "redacted_thinking")
            ]
    return chat
