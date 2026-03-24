
from database import get_connection
import bcrypt

class Admin:
    def __init__(self, admin_id=None, username="", password="", email="", role="admin"):
        self.admin_id = admin_id
        self.username = username
        self.password = password
        self.email = email
        self.role = role

    def __repr__(self):
        return f"Admin(id={self.admin_id}, username={self.username}, role={self.role})"

    @staticmethod
    def _row_to_obj(row):
        if row is None:
            return None
        return Admin(
            admin_id=row["admin_id"],
            username=row["username"],
            password=row["password"],
            email=row["email"],
            role=row["role"]
        )

    @staticmethod
    def create(username, password, email="", role="admin"):
        # hash password
        hashed_pw = bcrypt.hashpw(password.encode(), bcrypt.gensalt())

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO Admins (username, password, email, role)
            VALUES (?, ?, ?, ?)
            """,
            (username, hashed_pw, email, role)
        )
        conn.commit()
        admin_id = cursor.lastrowid
        conn.close()
        return Admin.get_by_id(admin_id)

    @staticmethod
    def get_by_id(admin_id):
        conn = get_connection()
        row = conn.execute(
            "SELECT * FROM Admins WHERE admin_id=?", (admin_id,)
        ).fetchone()
        conn.close()
        return Admin._row_to_obj(row)

    @staticmethod
    def get_all():
        conn = get_connection()
        rows = conn.execute("SELECT * FROM Admins").fetchall()
        conn.close()
        return [Admin._row_to_obj(r) for r in rows]

    @staticmethod
    def get_by_username(username):
        conn = get_connection()
        row = conn.execute(
            "SELECT * FROM Admins WHERE username=?", (username,)
        ).fetchone()
        conn.close()
        return Admin._row_to_obj(row)