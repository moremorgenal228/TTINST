import json
from pathlib import Path
from typing import Dict

DB_PATH = Path("./users_db.json")

def ensure_db():
    if not DB_PATH.exists():
        DB_PATH.write_text(json.dumps({}))

def read_db() -> Dict:
    ensure_db()
    try:
        return json.loads(DB_PATH.read_text())
    except Exception:
        return {}

def write_db(data: Dict):
    DB_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2))

def set_user(user_id: int, obj: dict):
    data = read_db()
    data[str(user_id)] = obj
    write_db(data)

def get_user(user_id: int):
    return read_db().get(str(user_id))
