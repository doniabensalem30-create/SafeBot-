from models.rfid_card import RFIDCard


class RFIDController:


    @staticmethod
    def assign_card(
        employee_id: int,
        rfid_uid: str,
        issue_date: str = None,
        status: str = "active"
    ) -> dict:

        if not rfid_uid.strip():
            return {
                "success": False,
                "message": "RFID UID is required"
            }

        try:
            employee_id = int(employee_id)
        except ValueError:
            return {
                "success": False,
                "message": "Invalid Employee ID"
            }


        existing = RFIDCard.get_by_uid(rfid_uid)
        if existing:
            return {
                "success": False,
                "message": "RFID already assigned"
            }

        card = RFIDCard.create(
            employee_id=employee_id,
            rfid_uid=rfid_uid.strip(),
            issue_date=issue_date,
            status=status
        )

        return {
            "success": True,
            "message": f"RFID assigned to employee {employee_id}",
            "data": card
        }


    @staticmethod
    def list_all() -> dict:
        cards = RFIDCard.get_all()

        return {
            "success": True,
            "data": cards,
            "count": len(cards)
        }


    @staticmethod
    def get_by_uid(rfid_uid: str) -> dict:
        card = RFIDCard.get_by_uid(rfid_uid)

        if not card:
            return {
                "success": False,
                "message": "RFID not found"
            }

        return {
            "success": True,
            "data": card
        }


    @staticmethod
    def get_by_employee(employee_id: int) -> dict:
        try:
            employee_id = int(employee_id)
        except ValueError:
            return {
                "success": False,
                "message": "Invalid Employee ID"
            }

        cards = RFIDCard.get_by_employee(employee_id)

        return {
            "success": True,
            "data": cards,
            "count": len(cards)
        }


    @staticmethod
    def update(
        card_id: int,
        rfid_uid: str,
        issue_date: str,
        status: str
    ) -> dict:

        try:
            card_id = int(card_id)
        except ValueError:
            return {
                "success": False,
                "message": "Invalid Card ID"
            }

        ok = RFIDCard.update(
            card_id,
            rfid_uid.strip(),
            issue_date,
            status.strip()
        )

        if not ok:
            return {
                "success": False,
                "message": "RFID card not found"
            }

        return {
            "success": True,
            "message": f"RFID card {card_id} updated successfully"
        }


    @staticmethod
    def delete(card_id: int) -> dict:
        try:
            card_id = int(card_id)
        except ValueError:
            return {
                "success": False,
                "message": "Invalid Card ID"
            }

        ok = RFIDCard.delete(card_id)

        if not ok:
            return {
                "success": False,
                "message": "RFID card not found"
            }

        return {
            "success": True,
            "message": f"RFID card {card_id} deleted successfully"
        }
