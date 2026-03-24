from database import get_connection

class Device:
    def __init__(self, device_id=None, device_name="", location="", ip_address="", status=""):
        self.device_id = device_id
        self.device_name = device_name
        self.location = location
        self.ip_address = ip_address
        self.status = status

    def __repr__(self):
        return f"Device(id={self.device_id}, name={self.device_name}, location={self.location})"

    @staticmethod
    def _row_to_obj(row):
        if row is None:
            return None
        return Device(
            device_id=row["device_id"],
            device_name=row["device_name"],
            location=row["location"],
            ip_address=row["ip_address"],
            status=row["status"]
        )


    @staticmethod
    def create(device_name, location="", ip_address="", status=""):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO Devices(device_name, location, ip_address, status)
            VALUES (?, ?, ?, ?)
        """, (device_name, location, ip_address, status))
        conn.commit()
        device_id = cursor.lastrowid
        conn.close()
        return Device.get_by_id(device_id)


    @staticmethod
    def get_all():
        conn = get_connection()
        rows = conn.execute("SELECT * FROM Devices").fetchall()
        conn.close()
        return [Device._row_to_obj(r) for r in rows]


    @staticmethod
    def get_by_id(device_id):
        conn = get_connection()
        row = conn.execute("SELECT * FROM Devices WHERE device_id=?", (device_id,)).fetchone()
        conn.close()
        return Device._row_to_obj(row)


    @staticmethod
    def delete(device_id):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM Devices WHERE device_id=?", (device_id,))
        conn.commit()
        affected = cursor.rowcount
        conn.close()
        return affected > 0

    @staticmethod
    def update(device_id, device_name=None, location=None, ip_address=None, status=None):
        device = Device.get_by_id(device_id)
        if not device:
            return False

        device.device_name = device_name if device_name is not None else device.device_name
        device.location = location if location is not None else device.location
        device.ip_address = ip_address if ip_address is not None else device.ip_address
        device.status = status if status is not None else device.status

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE Devices SET device_name=?, location=?, ip_address=?, status=?
            WHERE device_id=?
        """, (device.device_name, device.location, device.ip_address, device.status, device.device_id))
        conn.commit()
        affected = cursor.rowcount
        conn.close()
        return affected > 0


    @staticmethod
    def search(keyword):
        keyword = f"%{keyword}%"
        conn = get_connection()
        rows = conn.execute("""
            SELECT * FROM Devices
            WHERE device_name LIKE ? OR location LIKE ?
        """, (keyword, keyword)).fetchall()
        conn.close()
        return [Device._row_to_obj(r) for r in rows]
