import sqlite3


class TriangleDatabase:
    def __init__(self, db_path: str = "triangles.db"):
        self.conn = sqlite3.connect(db_path)
        self._create_table()

    def _create_table(self):
        with self.conn:
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS triangles (
                    a TEXT,
                    b TEXT,
                    c TEXT,
                    triangle_type TEXT,
                    error_message TEXT,
                    PRIMARY KEY (a, b, c)
                )
            """)

    def add_record(self, a: str, b: str, c: str, triangle_type: str, error_message: str):
        with self.conn:
            self.conn.execute(
                "INSERT OR REPLACE INTO triangles VALUES (?, ?, ?, ?, ?)",
                (str(a), str(b), str(c), triangle_type, error_message)
            )

    def get_record(self, a: str, b: str, c: str):
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT triangle_type, error_message FROM triangles WHERE a=? AND b=? AND c=?",
            (str(a), str(b), str(c))
        )
        return cursor.fetchone()

    def delete_record(self, a: str, b: str, c: str):
        with self.conn:
            self.conn.execute(
                "DELETE FROM triangles WHERE a=? AND b=? AND c=?",
                (str(a), str(b), str(c))
            )

    def close(self):
        self.conn.close()