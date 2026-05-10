import sqlite3
from datetime import datetime
from typing import List, Tuple

DB_PATH = "flowpilot.db"


class Database:
    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path

    def _connect(self):
        return sqlite3.connect(self.db_path)

    def init_db(self):
        with self._connect() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS workflows (
                    id        INTEGER PRIMARY KEY AUTOINCREMENT,
                    name      TEXT    NOT NULL,
                    input_type TEXT   NOT NULL,
                    task_type TEXT    NOT NULL,
                    timestamp TEXT    NOT NULL,
                    status    TEXT    NOT NULL,
                    result    TEXT
                )
            """)
            conn.commit()

    def save_workflow(
        self,
        name: str,
        input_type: str,
        task_type: str,
        status: str,
        result: str,
    ):
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self._connect() as conn:
            conn.execute(
                """INSERT INTO workflows
                   (name, input_type, task_type, timestamp, status, result)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (name, input_type, task_type, ts, status, result),
            )
            conn.commit()

    def get_workflows(
        self,
        input_type_filter: str = "All",
        status_filter: str = "All",
        limit: int = 50,
    ) -> List[Tuple]:
        query = "SELECT * FROM workflows"
        conditions, params = [], []

        if input_type_filter != "All":
            conditions.append("input_type = ?")
            params.append(input_type_filter)
        if status_filter != "All":
            conditions.append("status = ?")
            params.append(status_filter)

        if conditions:
            query += " WHERE " + " AND ".join(conditions)
        query += " ORDER BY timestamp DESC LIMIT ?"
        params.append(limit)

        with self._connect() as conn:
            return conn.execute(query, params).fetchall()

    def get_recent_workflows(self, limit: int = 5) -> List[Tuple]:
        with self._connect() as conn:
            return conn.execute(
                "SELECT * FROM workflows ORDER BY timestamp DESC LIMIT ?",
                (limit,),
            ).fetchall()

    def get_stats(self) -> dict:
        with self._connect() as conn:
            total = conn.execute("SELECT COUNT(*) FROM workflows").fetchone()[0]
            files = conn.execute(
                "SELECT COUNT(*) FROM workflows WHERE input_type IN ('PDF','CSV')"
            ).fetchone()[0]
            reports = conn.execute(
                "SELECT COUNT(*) FROM workflows WHERE task_type LIKE '%Report%'"
            ).fetchone()[0]
            last = conn.execute(
                "SELECT status FROM workflows ORDER BY timestamp DESC LIMIT 1"
            ).fetchone()

        return {
            "total_workflows": total,
            "uploaded_files": files,
            "reports_generated": reports,
            "last_status": last[0] if last else "N/A",
        }

    def get_workflow_by_id(self, workflow_id: int):
        with self._connect() as conn:
            return conn.execute(
                "SELECT * FROM workflows WHERE id = ?", (workflow_id,)
            ).fetchone()

    def delete_workflow(self, workflow_id: int):
        with self._connect() as conn:
            conn.execute("DELETE FROM workflows WHERE id = ?", (workflow_id,))
            conn.commit()

    def clear_history(self):
        with self._connect() as conn:
            conn.execute("DELETE FROM workflows")
            conn.commit()
