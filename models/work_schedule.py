from database import get_connection

class WorkSchedule:
    def __init__(self, schedule_id=None, employee_id=None, work_start_time=None, work_end_time=None, working_days=""):
        self.schedule_id = schedule_id
        self.employee_id = employee_id
        self.work_start_time = work_start_time
        self.work_end_time = work_end_time
        self.working_days = working_days

    def __repr__(self):
        return f"WorkSchedule(id={self.schedule_id}, emp={self.employee_id}, days={self.working_days})"

    @staticmethod
    def _row_to_obj(row):
        if row is None:
            return None
        return WorkSchedule(
            schedule_id=row["schedule_id"],
            employee_id=row["employee_id"],
            work_start_time=row["work_start_time"],
            work_end_time=row["work_end_time"],
            working_days=row["working_days"]
        )


    @staticmethod
    def create(employee_id, work_start_time=None, work_end_time=None, working_days=""):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO Work_Schedule(employee_id, work_start_time, work_end_time, working_days)
            VALUES (?, ?, ?, ?)
        """, (employee_id, work_start_time, work_end_time, working_days))
        conn.commit()
        sid = cursor.lastrowid
        conn.close()
        return WorkSchedule.get_by_id(sid)


    @staticmethod
    def get_all():
        conn = get_connection()
        rows = conn.execute("SELECT * FROM Work_Schedule").fetchall()
        conn.close()
        return [WorkSchedule._row_to_obj(r) for r in rows]


    @staticmethod
    def get_by_id(schedule_id):
        conn = get_connection()
        row = conn.execute("SELECT * FROM Work_Schedule WHERE schedule_id=?", (schedule_id,)).fetchone()
        conn.close()
        return WorkSchedule._row_to_obj(row)


    @staticmethod
    def delete(schedule_id):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM Work_Schedule WHERE schedule_id=?", (schedule_id,))
        conn.commit()
        affected = cursor.rowcount
        conn.close()
        return affected > 0

    @staticmethod
    def update(schedule_id, employee_id=None, work_start_time=None, work_end_time=None, working_days=None):
        schedule = WorkSchedule.get_by_id(schedule_id)
        if not schedule:
            return False

        schedule.employee_id = employee_id if employee_id is not None else schedule.employee_id
        schedule.work_start_time = work_start_time if work_start_time is not None else schedule.work_start_time
        schedule.work_end_time = work_end_time if work_end_time is not None else schedule.work_end_time
        schedule.working_days = working_days if working_days is not None else schedule.working_days

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE Work_Schedule
            SET employee_id=?, work_start_time=?, work_end_time=?, working_days=?
            WHERE schedule_id=?
        """, (schedule.employee_id, schedule.work_start_time, schedule.work_end_time, schedule.working_days, schedule.schedule_id))
        conn.commit()
        affected = cursor.rowcount
        conn.close()
        return affected > 0

    @staticmethod
    def search(keyword):
        keyword = f"%{keyword}%"
        conn = get_connection()
        rows = conn.execute("""
            SELECT * FROM Work_Schedule
            WHERE working_days LIKE ? OR CAST(employee_id AS TEXT) LIKE ?
        """, (keyword, keyword)).fetchall()
        conn.close()
        return [WorkSchedule._row_to_obj(r) for r in rows]
