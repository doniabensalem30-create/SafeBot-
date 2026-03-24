from models.work_schedule import WorkSchedule

class WorkScheduleController:


    @staticmethod
    def create(employee_id, work_start_time=None, work_end_time=None, working_days=""):
        if not employee_id:
            return {"success": False, "message": "Employee ID is required"}

        schedule = WorkSchedule.create(employee_id, work_start_time, work_end_time, working_days)
        return {
            "success": True,
            "message": f"Work schedule created for Employee {employee_id}",
            "data": schedule
        }


    @staticmethod
    def list_all():
        schedules = WorkSchedule.get_all()
        return {"success": True, "count": len(schedules), "data": schedules}


    @staticmethod
    def get(schedule_id):
        schedule = WorkSchedule.get_by_id(schedule_id)
        if not schedule:
            return {"success": False, "message": "Work schedule not found"}
        return {"success": True, "data": schedule}


    @staticmethod
    def update(schedule_id, employee_id=None, work_start_time=None, work_end_time=None, working_days=None):
        ok = WorkSchedule.update(schedule_id, employee_id, work_start_time, work_end_time, working_days)
        if not ok:
            return {"success": False, "message": "Work schedule not found or no changes"}
        return {"success": True, "message": f"Work schedule {schedule_id} updated successfully"}


    @staticmethod
    def delete(schedule_id):
        ok = WorkSchedule.delete(schedule_id)
        if not ok:
            return {"success": False, "message": "Work schedule not found"}
        return {"success": True, "message": f"Work schedule {schedule_id} deleted successfully"}

    @staticmethod
    def search(keyword):
        if not keyword.strip():
            return {"success": False, "message": "Keyword required"}
        result = WorkSchedule.search(keyword.strip())
        return {"success": True, "count": len(result), "data": result}
