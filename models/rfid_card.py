from database import get_connection


class RFIDCard:
    def __init__(
        self,
        card_id=None,
        employee_id=None,
        rfid_uid="",
        issue_date=None,
        status="active"
    ):
        self.card_id = card_id
        self.employee_id = employee_id
        self.rfid_uid = rfid_uid
        self.issue_date = issue_date
        self.status = status

    def __repr__(self):
        return f"RFIDCard(card_id={self.card_id}, uid={self.rfid_uid}, employee_id={self.employee_id})"

    @staticmethod
    def _row_to_obj(row):
        if row is None:
            return None

        return RFIDCard(
            card_id=row["card_id"],
            employee_id=row["employee_id"],
            rfid_uid=row["rfid_uid"],
            issue_date=row["issue_date"],
            status=row["status"]
        )


    @staticmethod
    def create(
        employee_id: int,
        rfid_uid: str,
        issue_date: str = None,
        status: str = "active"
    ) -> "RFIDCard":

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO RFID_Cards (employee_id, rfid_uid, issue_date, status)
            VALUES (?, ?, ?, ?)
            """,
            (employee_id, rfid_uid, issue_date, status)
        )

        conn.commit()
        card_id = cursor.lastrowid
        conn.close()

        return RFIDCard.get_by_id(card_id)


    @staticmethod
    def get_all() -> list["RFIDCard"]:
        conn = get_connection()

        rows = conn.execute(
            "SELECT * FROM RFID_Cards ORDER BY card_id"
        ).fetchall()

        conn.close()

        return list(map(RFIDCard._row_to_obj, rows))


    @staticmethod
    def get_by_id(card_id: int) -> "RFIDCard | None":
        conn = get_connection()

        row = conn.execute(
            "SELECT * FROM RFID_Cards WHERE card_id=?",
            (card_id,)
        ).fetchone()

        conn.close()

        return RFIDCard._row_to_obj(row)


    @staticmethod
    def get_by_uid(rfid_uid: str) -> "RFIDCard | None":
        conn = get_connection()

        row = conn.execute(
            "SELECT * FROM RFID_Cards WHERE rfid_uid=?",
            (rfid_uid,)
        ).fetchone()

        conn.close()

        return RFIDCard._row_to_obj(row)


    @staticmethod
    def get_by_employee(employee_id: int) -> list["RFIDCard"]:
        conn = get_connection()

        rows = conn.execute(
            "SELECT * FROM RFID_Cards WHERE employee_id=?",
            (employee_id,)
        ).fetchall()

        conn.close()

        return list(map(RFIDCard._row_to_obj, rows))


    @staticmethod
    def update(
        card_id: int,
        rfid_uid: str,
        issue_date: str,
        status: str
    ) -> bool:

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            UPDATE RFID_Cards
            SET rfid_uid=?, issue_date=?, status=?
            WHERE card_id=?
            """,
            (rfid_uid, issue_date, status, card_id)
        )

        conn.commit()
        affected_rows = cursor.rowcount
        conn.close()

        return affected_rows > 0


    @staticmethod
    def delete(card_id: int) -> bool:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "DELETE FROM RFID_Cards WHERE card_id=?",
            (card_id,)
        )

        conn.commit()
        affected_rows = cursor.rowcount
        conn.close()

        return affected_rows > 0
