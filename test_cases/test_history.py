from anthropic.types import TextBlock

from src.history import load_chat, save_chat


def test_saved_chat_loads_back_the_same(tmp_path):
    path = tmp_path / "chat.json"
    chat = [{"role": "user", "content": "Is C103 open?"}]

    save_chat(chat, path)

    assert load_chat(path) == chat


def test_missing_file_gives_empty_chat(tmp_path):
    path = tmp_path / "no_such_file.json"

    assert load_chat(path) == []


def test_sdk_objects_are_saved_as_dictionaries(tmp_path):
    path = tmp_path / "chat.json"
    block = TextBlock(type="text", text="It is closed.")
    chat = [{"role": "assistant", "content": [block]}]

    save_chat(chat, path)

    assert load_chat(path)[0]["content"][0]["text"] == "It is closed."


def test_old_thinking_is_removed_on_load(tmp_path):
    path = tmp_path / "chat.json"
    chat = [
        {"role": "user", "content": "Is C103 open?"},
        {
            "role": "assistant",
            "content": [
                {"type": "thinking", "thinking": "", "signature": "abc"},
                {"type": "text", "text": "It is closed."},
            ],
        },
    ]
    save_chat(chat, path)

    loaded = load_chat(path)

    assert loaded[0]["content"] == "Is C103 open?"
    assert loaded[1]["content"] == [{"type": "text", "text": "It is closed."}]
