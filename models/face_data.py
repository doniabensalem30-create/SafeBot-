from database import get_connection

class FaceData:
    def __init__(self, face_id=None, employee_id=None, face_encoding="", image_path="", created_at=None):
        self.face_id = face_id
        self.employee_id = employee_id
        self.face_encoding = face_encoding
        self.image_path = image_path
        self.created_at = created_at

    def __repr__(self):
        return f"FaceData(face_id={self.face_id}, emp_id={self.employee_id})"

    @staticmethod
    def _row_to_obj(row):
        if row is None:
            return None
        return FaceData(
            face_id=row["face_id"],
            employee_id=row["employee_id"],
            face_encoding=row["face_encoding"],
            image_path=row["image_path"],
            created_at=row["created_at"]
        )


    @staticmethod
    def create(employee_id:int, face_encoding:str, image_path:str, created_at:str=None) -> "FaceData":
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO Face_Data(employee_id, face_encoding, image_path, created_at) VALUES(?,?,?,?)",
            (employee_id, face_encoding, image_path, created_at)
        )
        conn.commit()
        face_id = cursor.lastrowid
        conn.close()
        return FaceData.get_by_id(face_id)


    @staticmethod
    def get_all() -> list["FaceData"]:
        conn = get_connection()
        rows = conn.execute("SELECT * FROM Face_Data").fetchall()
        conn.close()
        return list(map(FaceData._row_to_obj, rows))


    @staticmethod
    def get_by_id(face_id:int) -> "FaceData|None":
        conn = get_connection()
        row = conn.execute("SELECT * FROM Face_Data WHERE face_id=?", (face_id,)).fetchone()
        conn.close()
        return FaceData._row_to_obj(row)


    @staticmethod
    def delete(face_id:int) -> bool:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM Face_Data WHERE face_id=?", (face_id,))
        conn.commit()
        affected_rows = cursor.rowcount
        conn.close()
        return affected_rows > 0


    @staticmethod
    def update(face_id:int, employee_id:int=None, face_encoding:str=None, image_path:str=None, created_at:str=None) -> bool:
        face = FaceData.get_by_id(face_id)
        if not face:
            return False

        face.employee_id = employee_id if employee_id is not None else face.employee_id
        face.face_encoding = face_encoding if face_encoding is not None else face.face_encoding
        face.image_path = image_path if image_path is not None else face.image_path
        face.created_at = created_at if created_at is not None else face.created_at

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE Face_Data
            SET employee_id=?, face_encoding=?, image_path=?, created_at=?
            WHERE face_id=?
        """, (face.employee_id, face.face_encoding, face.image_path, face.created_at, face.face_id))
        conn.commit()
        affected = cursor.rowcount
        conn.close()
        return affected > 0


    @staticmethod
    def search(keyword:str) -> list["FaceData"]:
        keyword = f"%{keyword}%"
        conn = get_connection()
        rows = conn.execute("""
            SELECT * FROM Face_Data
            WHERE CAST(employee_id AS TEXT) LIKE ?
        """, (keyword,)).fetchall()
        conn.close()
        return [FaceData._row_to_obj(r) for r in rows]
