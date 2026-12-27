
import json
import uuid

from pathlib import Path
from datetime import datetime, timezone
from threading import Lock


# Project root: rag_train/
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Conversation storage directory
CONVERSATION_DIR = PROJECT_ROOT / "data" / "conversations"

# Protect concurrent writes within this application process
_file_lock = Lock()


def current_timestamp() -> str:
    return datetime.now(timezone.utc).isoformat()


def get_conversation_path(
    user_id: str,
    conversation_id: str,
) -> Path:
    return (
        CONVERSATION_DIR
        / str(user_id)
        / f"{conversation_id}.json"
    )


def write_json_atomic(
    path: Path,
    data: dict,
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    temporary_path = path.with_suffix(".tmp")

    with temporary_path.open("w", encoding="utf-8") as file:
        json.dump(
            data,
            file,
            indent=4,
            ensure_ascii=False,
        )
        file.flush()

    temporary_path.replace(path)


def create_conversation_file(
    user_id: str,
    conversation_id: str,
) -> str:

    file_path = get_conversation_path(
        user_id,
        conversation_id,
    )

    timestamp = current_timestamp()

    conversation_data = {
        "conversation_id": str(conversation_id),
        "user_id": str(user_id),
        "created_at": timestamp,
        "updated_at": timestamp,
        "messages": [],
    }

    with _file_lock:

        if file_path.exists():
            raise FileExistsError(
                "Conversation already exists."
            )

        write_json_atomic(
            file_path,
            conversation_data,
        )

    return str(file_path)


def read_conversation(
    file_path: str,
) -> dict:

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            "Conversation file not found."
        )

    with _file_lock:

        with path.open("r", encoding="utf-8") as file:
            data = json.load(file)

    if not isinstance(data, dict):
        raise ValueError("Invalid conversation format.")

    # Backward compatibility with existing JSON files
    data.setdefault("messages", [])

    return data


def append_message(
    file_path: str,
    role: str,
    content: str,
    sources: list | None = None,
    evaluation: dict | None = None,
) -> dict:

    if role not in {"user", "assistant"}:
        raise ValueError("Invalid message role.")

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            "Conversation file not found."
        )

    message = {
        "message_id": str(uuid.uuid4()),
        "role": role,
        "content": content,
        "timestamp": current_timestamp(),
        "metadata": {
            "sources": sources or [],
            "evaluation": evaluation or {},
        },
    }

    with _file_lock:

        with path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        data.setdefault("messages", [])

        data["messages"].append(message)
        data["updated_at"] = current_timestamp()

        write_json_atomic(path, data)

    return message


def delete_conversation_file(
    file_path: str,
) -> None:

    path = Path(file_path)

    with _file_lock:

        if path.exists():
            path.unlink()
