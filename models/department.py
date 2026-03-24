from database import get_connection


class Department:
    def __init__(self, department_id=None, department_name="", description=""):
        self.department_id = department_id
        self.department_name = department_name
        self.description = description

    def __repr__(self):
        return f"Department({self.department_id}, {self.department_name})"

    @staticmethod
    def _row_to_obj(row):
        if row is None:
            return None
        return Department(
            department_id=row["department_id"],
            department_name=row["department_name"],
            description=row["description"]
        )


    @staticmethod
    def create(department_name: str, description: str = "") -> "Department":
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO Department(department_name, description) VALUES(?, ?)",
            (department_name, description)
        )

        conn.commit()
        department_id = cursor.lastrowid
        conn.close()

        return Department.get_by_id(department_id)

    @staticmethod
    def get_all() -> list["Department"]:
        conn = get_connection()
        rows = conn.execute("SELECT * FROM Department ORDER BY department_id").fetchall()
        conn.close()

        return list(map(Department._row_to_obj, rows))


    @staticmethod
    def get_by_id(department_id: int) -> "Department | None":
        conn = get_connection()

        row = conn.execute(
            "SELECT * FROM Department WHERE department_id=?",
            (department_id,)
        ).fetchone()

        conn.close()
        return Department._row_to_obj(row)


    @staticmethod
    def search(keyword: str) -> list["Department"]:
        conn = get_connection()

        pattern = f"%{keyword}%"

        rows = conn.execute(
            """
            SELECT * FROM Department
            WHERE department_name LIKE ?
            OR description LIKE ?
            """,
            (pattern, pattern)
        ).fetchall()

        conn.close()

        return list(map(Department._row_to_obj, rows))


    @staticmethod
    def update(department_id: int, department_name: str, description: str) -> bool:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            UPDATE Department
            SET department_name=?, description=?
            WHERE department_id=?
            """,
            (department_name, description, department_id)
        )

        conn.commit()
        affected_rows = cursor.rowcount
        conn.close()

        return affected_rows > 0


    @staticmethod
    def delete(department_id: int) -> bool:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "DELETE FROM Department WHERE department_id=?",
            (department_id,)
        )

        conn.commit()
        affected_rows = cursor.rowcount
        conn.close()

        return affected_rows > 0
