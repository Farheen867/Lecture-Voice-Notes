
import json
import uuid
from pathlib import Path
from datetime import datetime

HISTORY_PATH = Path(__file__).resolve().parents[1] / "history.json"


def _write_history(history):
    HISTORY_PATH.parent.mkdir(parents=True, exist_ok=True)

    temp_path = HISTORY_PATH.with_suffix(".tmp")

    temp_path.write_text(
        json.dumps(history, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    temp_path.replace(HISTORY_PATH)


def load_history():
    if not HISTORY_PATH.exists():
        return []

    try:
        data = json.loads(
            HISTORY_PATH.read_text(encoding="utf-8")
        )

        if not isinstance(data, list):
            return []

        changed = False

        for item in data:
            if not isinstance(item, dict):
                continue

            if not item.get("id"):
                item["id"] = str(uuid.uuid4())
                changed = True

            if "recommendations" not in item:
                item["recommendations"] = (
                    "No recommendations saved for this lecture."
                )
                changed = True

            if "quiz" not in item:
                item["quiz"] = "No quiz saved for this lecture."
                changed = True

        data = [item for item in data if isinstance(item, dict)]

        if changed:
            _write_history(data)

        return data

    except (json.JSONDecodeError, OSError):
        return []


def save_history_entry(lecture):
    history = load_history()

    entry = dict(lecture)
    entry["id"] = str(uuid.uuid4())

    entry.setdefault(
        "date",
        datetime.now().strftime("%d-%m-%Y %H:%M"),
    )

    history.insert(0, entry)

    _write_history(history)

    return entry


def delete_history_entry(lecture_id):
    history = load_history()

    updated_history = [
        item for item in history
        if str(item.get("id")) != str(lecture_id)
    ]

    if len(updated_history) == len(history):
        return False

    _write_history(updated_history)

    return True


def format_duration(seconds):
    seconds = max(0, int(seconds))
    minutes, seconds = divmod(seconds, 60)

    return f"{minutes}m {seconds}s"
