from database import get_connection

class Attendance:
    def __init__(self, attendance_id=None, employee_id=None, date=None, check_in_time=None, check_out_time=None, total_hours=0.0):
        self.attendance_id = attendance_id
        self.employee_id = employee_id
        self.date = date
        self.check_in_time = check_in_time
        self.check_out_time = check_out_time
        self.total_hours = total_hours

    def __repr__(self):
        return f"Attendance(id={self.attendance_id}, emp={self.employee_id}, date={self.date})"

    @staticmethod
    def _row_to_obj(row):
        if row is None:
            return None
        return Attendance(
            attendance_id=row["attendance_id"],
            employee_id=row["employee_id"],
            date=row["date"],
            check_in_time=row["check_in_time"],
            check_out_time=row["check_out_time"],
            total_hours=row["total_hours"]
        )


    @staticmethod
    def create(employee_id, date=None, check_in_time=None, check_out_time=None, total_hours=0.0):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO Attendance(employee_id, date, check_in_time, check_out_time, total_hours)
            VALUES (?, ?, ?, ?, ?)
        """, (employee_id, date, check_in_time, check_out_time, total_hours))
        conn.commit()
        aid = cursor.lastrowid
        conn.close()
        return Attendance.get_by_id(aid)

    @staticmethod
    def get_all():
        conn = get_connection()
        rows = conn.execute("SELECT * FROM Attendance").fetchall()
        conn.close()
        return [Attendance._row_to_obj(r) for r in rows]


    @staticmethod
    def get_by_id(attendance_id):
        conn = get_connection()
        row = conn.execute("SELECT * FROM Attendance WHERE attendance_id=?", (attendance_id,)).fetchone()
        conn.close()
        return Attendance._row_to_obj(row)


    @staticmethod
    def delete(attendance_id):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM Attendance WHERE attendance_id=?", (attendance_id,))
        conn.commit()
        affected = cursor.rowcount
        conn.close()
        return affected > 0


    @staticmethod
    def update(attendance_id, employee_id=None, date=None, check_in_time=None, check_out_time=None, total_hours=None):
        attendance = Attendance.get_by_id(attendance_id)
        if not attendance:
            return False

        attendance.employee_id = employee_id if employee_id is not None else attendance.employee_id
        attendance.date = date if date is not None else attendance.date
        attendance.check_in_time = check_in_time if check_in_time is not None else attendance.check_in_time
        attendance.check_out_time = check_out_time if check_out_time is not None else attendance.check_out_time
        attendance.total_hours = total_hours if total_hours is not None else attendance.total_hours

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE Attendance
            SET employee_id=?, date=?, check_in_time=?, check_out_time=?, total_hours=?
            WHERE attendance_id=?
        """, (attendance.employee_id, attendance.date, attendance.check_in_time,
              attendance.check_out_time, attendance.total_hours, attendance.attendance_id))
        conn.commit()
        affected = cursor.rowcount
        conn.close()
        return affected > 0


    @staticmethod
    def search(keyword):
        keyword = f"%{keyword}%"
        conn = get_connection()
        rows = conn.execute("""
            SELECT * FROM Attendance
            WHERE CAST(employee_id AS TEXT) LIKE ? OR date LIKE ?
        """, (keyword, keyword)).fetchall()
        conn.close()
        return [Attendance._row_to_obj(r) for r in rows]
