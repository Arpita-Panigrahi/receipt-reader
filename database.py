import json, sqlite3
from contextlib import closing
from datetime import datetime, timezone
from config import DB_PATH
from receipt_schema import Receipt


def _conn(path=DB_PATH):
    c = sqlite3.connect(path)
    c.row_factory = sqlite3.Row
    return c


def init_db(path=DB_PATH):
    with closing(_conn(path)) as c, c:
        c.execute("""CREATE TABLE IF NOT EXISTS receipts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            image_hash TEXT UNIQUE NOT NULL,
            receipt_json TEXT NOT NULL,
            extra_json TEXT NOT NULL,
            created_at TEXT NOT NULL)""")


def _rec(row):
    if row is None:
        return None
    return {"id": row["id"], "hash": row["image_hash"], "created_at": row["created_at"],
            "receipt": Receipt.model_validate_json(row["receipt_json"]),
            **json.loads(row["extra_json"])}


def insert(h, receipt, warnings=(), ambiguous=(), path=DB_PATH):
    extra = json.dumps({"warnings": list(warnings), "ambiguous": list(ambiguous)})
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    try:
        with closing(_conn(path)) as c, c:
            return c.execute("INSERT INTO receipts (image_hash, receipt_json, extra_json, created_at) "
                             "VALUES (?,?,?,?)", (h, receipt.model_dump_json(), extra, now)).lastrowid
    except sqlite3.IntegrityError:
        return None


def get_by_hash(h, path=DB_PATH):
    with closing(_conn(path)) as c:
        return _rec(c.execute("SELECT * FROM receipts WHERE image_hash=?", (h,)).fetchone())


def list_all(limit=50, path=DB_PATH):
    with closing(_conn(path)) as c:
        return [_rec(r) for r in c.execute("SELECT * FROM receipts ORDER BY id DESC LIMIT ?", (limit,))]


def update(rid, receipt, path=DB_PATH):
    with closing(_conn(path)) as c, c:
        return c.execute("UPDATE receipts SET receipt_json=? WHERE id=?",
                         (receipt.model_dump_json(), rid)).rowcount > 0


def delete(rid, path=DB_PATH):
    with closing(_conn(path)) as c, c:
        return c.execute("DELETE FROM receipts WHERE id=?", (rid,)).rowcount > 0
