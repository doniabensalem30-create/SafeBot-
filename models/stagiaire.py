from database import get_connection

class Stagiaire:
    def __init__(self, stagiaire_id=None, supervisor_employee_id=None, first_name="", last_name="", email="", phone="", school="", internship_start=None, internship_end=None):
        self.stagiaire_id = stagiaire_id
        self.supervisor_employee_id = supervisor_employee_id
        self.first_name = first_name
        self.last_name = last_name
        self.email = email
        self.phone = phone
        self.school = school
        self.internship_start = internship_start
        self.internship_end = internship_end

    def __repr__(self):
        return f"Stagiaire(id={self.stagiaire_id}, supervisor={self.supervisor_employee_id}, name={self.first_name} {self.last_name})"

    @staticmethod
    def _row_to_obj(row):
        if row is None:
            return None
        return Stagiaire(
            stagiaire_id=row["stagiaire_id"],
            supervisor_employee_id=row["supervisor_employee_id"],
            first_name=row["first_name"],
            last_name=row["last_name"],
            email=row["email"],
            phone=row["phone"],
            school=row["school"],
            internship_start=row["internship_start"],
            internship_end=row["internship_end"]
        )

    @staticmethod
    def create(supervisor_employee_id, first_name, last_name, email="", phone="", school="", internship_start=None, internship_end=None):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO Stagiaires(supervisor_employee_id, first_name, last_name, email, phone, school, internship_start, internship_end)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (supervisor_employee_id, first_name, last_name, email, phone, school, internship_start, internship_end))
        conn.commit()
        sid = cursor.lastrowid
        conn.close()
        return Stagiaire.get_by_id(sid)

    @staticmethod
    def get_all():
        conn = get_connection()
        rows = conn.execute("SELECT * FROM Stagiaires").fetchall()
        conn.close()
        return [Stagiaire._row_to_obj(r) for r in rows]

    @staticmethod
    def get_by_id(stagiaire_id):
        conn = get_connection()
        row = conn.execute("SELECT * FROM Stagiaires WHERE stagiaire_id=?", (stagiaire_id,)).fetchone()
        conn.close()
        return Stagiaire._row_to_obj(row)

    @staticmethod
    def delete(stagiaire_id):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM Stagiaires WHERE stagiaire_id=?", (stagiaire_id,))
        conn.commit()
        affected = cursor.rowcount
        conn.close()
        return affected > 0
