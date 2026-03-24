from models.department import Department


class DepartmentController:


    @staticmethod
    def create(department_name: str, description: str = "") -> dict:

        if not department_name.strip():
            return {
                "success": False,
                "message": "Department name is required"
            }

        dept = Department.create(
            department_name=department_name.strip(),
            description=description.strip()
        )

        return {
            "success": True,
            "message": f"Department '{dept.department_name}' created successfully",
            "data": dept
        }


    @staticmethod
    def list_all() -> dict:
        departments = Department.get_all()

        return {
            "success": True,
            "data": departments,
            "count": len(departments)
        }


    @staticmethod
    def get(department_id: int) -> dict:
        try:
            department_id = int(department_id)
        except ValueError:
            return {
                "success": False,
                "message": "Invalid Department ID"
            }

        dept = Department.get_by_id(department_id)

        if not dept:
            return {
                "success": False,
                "message": "Department not found"
            }

        return {
            "success": True,
            "data": dept
        }


    @staticmethod
    def search(keyword: str) -> dict:
        if not keyword.strip():
            return {
                "success": False,
                "message": "Search keyword cannot be empty"
            }

        result = Department.search(keyword.strip())

        return {
            "success": True,
            "data": result,
            "count": len(result)
        }


    @staticmethod
    def update(
        department_id: int,
        department_name: str,
        description: str = ""
    ) -> dict:

        try:
            department_id = int(department_id)
        except ValueError:
            return {
                "success": False,
                "message": "Invalid Department ID"
            }

        if not department_name.strip():
            return {
                "success": False,
                "message": "Department name is required"
            }

        ok = Department.update(
            department_id,
            department_name.strip(),
            description.strip()
        )

        if not ok:
            return {
                "success": False,
                "message": "Department not found"
            }

        return {
            "success": True,
            "message": f"Department {department_id} updated successfully"
        }


    @staticmethod
    def delete(department_id: int) -> dict:
        try:
            department_id = int(department_id)
        except ValueError:
            return {
                "success": False,
                "message": "Invalid Department ID"
            }

        ok = Department.delete(department_id)

        if not ok:
            return {
                "success": False,
                "message": "Department not found"
            }

        return {
            "success": True,
            "message": f"Department {department_id} deleted successfully"
        }
