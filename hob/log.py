"""One SQLite file per run. The engine writes it; nothing the hob does can."""
import json
import sqlite3
from pathlib import Path


class Log:
    def __init__(self, path):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path)
        self.db.execute("create table if not exists events (id integer primary key, t integer, day integer, "
                        "kind text, verb text, target text, ok integer, minutes integer, text text, body text)")
        self.db.execute("create table if not exists run (key text primary key, value text)")

    def meta(self, **kv):
        for k, v in kv.items():
            self.db.execute("insert or replace into run values (?, ?)", (k, json.dumps(v)))
        self.db.commit()

    def event(self, w, kind, verb="", target="", ok=True, minutes=0, text=""):
        self.db.execute("insert into events (t, day, kind, verb, target, ok, minutes, text, body) values (?,?,?,?,?,?,?,?,?)",
                        (w.t, w.day, kind, verb, target, int(ok), minutes, text, json.dumps(w.snapshot())))

    def close(self):
        self.db.commit()
        self.db.close()
