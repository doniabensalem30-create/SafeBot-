from database import get_connection

class AccessLog:
    def __init__(self, log_id=None, employee_id=None, device_id=None, scan_method="", scan_type="", status="", timestamp=None):
        self.log_id = log_id
        self.employee_id = employee_id
        self.device_id = device_id
        self.scan_method = scan_method
        self.scan_type = scan_type
        self.status = status
        self.timestamp = timestamp

    def __repr__(self):
        return f"AccessLog(id={self.log_id}, emp={self.employee_id}, device={self.device_id})"

    @staticmethod
    def _row_to_obj(row):
        if row is None:
            return None
        return AccessLog(
            log_id=row["log_id"],
            employee_id=row["employee_id"],
            device_id=row["device_id"],
            scan_method=row["scan_method"],
            scan_type=row["scan_type"],
            status=row["status"],
            timestamp=row["timestamp"]
        )

    @staticmethod
    def create(employee_id, device_id, scan_method="", scan_type="", status=""):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO Access_Logs(employee_id, device_id, scan_method, scan_type, status)
            VALUES (?, ?, ?, ?, ?)
        """, (employee_id, device_id, scan_method, scan_type, status))
        conn.commit()
        log_id = cursor.lastrowid
        conn.close()
        return AccessLog.get_by_id(log_id)

    @staticmethod
    def get_all():
        conn = get_connection()
        rows = conn.execute("SELECT * FROM Access_Logs").fetchall()
        conn.close()
        return [AccessLog._row_to_obj(r) for r in rows]

    @staticmethod
    def get_by_id(log_id):
        conn = get_connection()
        row = conn.execute("SELECT * FROM Access_Logs WHERE log_id=?", (log_id,)).fetchone()
        conn.close()
        return AccessLog._row_to_obj(row)

    @staticmethod
    def delete(log_id):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM Access_Logs WHERE log_id=?", (log_id,))
        conn.commit()
        affected = cursor.rowcount
        conn.close()
        return affected > 0
