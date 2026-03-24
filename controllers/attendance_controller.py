from models.attendance import Attendance

class AttendanceController:


    @staticmethod
    def create(employee_id, date=None, check_in_time=None, check_out_time=None, total_hours=0.0):
        if not employee_id:
            return {"success": False, "message": "Employee ID is required"}
        att = Attendance.create(employee_id, date, check_in_time, check_out_time, total_hours)
        return {
            "success": True,
            "message": f"Attendance record created for Employee {employee_id}",
            "data": att
        }

    @staticmethod
    def list_all():
        records = Attendance.get_all()
        return {"success": True, "count": len(records), "data": records}

    @staticmethod
    def get(attendance_id):
        record = Attendance.get_by_id(attendance_id)
        if not record:
            return {"success": False, "message": "Attendance record not found"}
        return {"success": True, "data": record}

    @staticmethod
    def update(attendance_id, employee_id=None, date=None, check_in_time=None, check_out_time=None, total_hours=None):
        ok = Attendance.update(attendance_id, employee_id, date, check_in_time, check_out_time, total_hours)
        if not ok:
            return {"success": False, "message": "Attendance record not found or no changes"}
        return {"success": True, "message": f"Attendance {attendance_id} updated successfully"}

    @staticmethod
    def delete(attendance_id):
        ok = Attendance.delete(attendance_id)
        if not ok:
            return {"success": False, "message": "Attendance record not found"}
        return {"success": True, "message": f"Attendance {attendance_id} deleted successfully"}


    @staticmethod
    def search(keyword):
        if not keyword.strip():
            return {"success": False, "message": "Keyword required"}
        result = Attendance.search(keyword.strip())
        return {"success": True, "count": len(result), "data": result}
