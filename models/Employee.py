from database import get_connection


class Employee:

    def __init__(
        self,
        employee_id=None,
        department_id=None,
        first_name="",
        last_name="",
        email="",
        phone="",
        position="",
        hire_date=None,
        contract_end_date=None,
        status="active",
        photo_path=None,
        salary=0.0
    ):
        self.employee_id = employee_id
        self.department_id = department_id
        self.first_name = first_name
        self.last_name = last_name
        self.email = email
        self.phone = phone
        self.position = position
        self.hire_date = hire_date
        self.contract_end_date = contract_end_date
        self.status = status
        self.salary = salary
        self.photo_path = photo_path

    def __repr__(self):
        return (
            f"Employee(employee_id={self.employee_id}, "
            f"name={self.first_name}, "
            f"last_name={self.last_name}, "
            f"position={self.position})"
        )

    @staticmethod
    def _row_to_obj(row):
        if row is None:
            return None

        keys = row.keys()

        return Employee(
            employee_id=row["employee_id"],
            department_id=row["department_id"] if "department_id" in keys else None,
            first_name=row["first_name"],
            last_name=row["last_name"],
            email=row["email"],
            phone=row["phone"],
            position=row["position"],
            hire_date=row["hire_date"] if "hire_date" in keys else None,
            contract_end_date=row["contract_end_date"] if "contract_end_date" in keys else None,
            status=row["status"] if "status" in keys else "active",
            salary=row["salary"] if "salary" in keys else 0.0,
            photo_path=row["photo_path"] if "photo_path" in keys else None
        )
    @staticmethod
    def create(
        first_name: str,
        last_name: str,
        email: str = "",
        phone: str = "",
        position: str = "",
        hire_date: str = None,
        contract_end_date: str = None,
        status: str = "active",
        salary: float = 0.0,
        department_id: int = None,
        photo_path: str = None
    ) -> "Employee":

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO Employee
            (department_id, first_name, last_name, email, phone,
             position,photo_path, hire_date, contract_end_date, status, salary)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?,?)
            """,
            (
                department_id,
                first_name,
                last_name,
                email,
                phone,
                position,
                photo_path,
                hire_date,
                contract_end_date,
                status,
                salary
            )
        )

        conn.commit()
        employee_id = cursor.lastrowid
        conn.close()

        return Employee.get_by_id(employee_id)

    @staticmethod
    def get_all() -> list["Employee"]:
        conn = get_connection()

        rows = conn.execute(
            "SELECT * FROM Employee ORDER BY employee_id"
        ).fetchall()

        conn.close()

        return list(map(Employee._row_to_obj, rows))

    @staticmethod
    def get_by_id(employee_id: int) -> "Employee | None":
        conn = get_connection()

        row = conn.execute(
            "SELECT * FROM Employee WHERE employee_id=?",
            (employee_id,)
        ).fetchone()

        conn.close()

        return Employee._row_to_obj(row)

    @staticmethod
    def search(keyword: str) -> list["Employee"]:
        conn = get_connection()

        pattern = f"%{keyword}%"

        rows = conn.execute(
            """
            SELECT * FROM Employee
            WHERE first_name LIKE ?
            OR last_name LIKE ?
            OR position LIKE ?
            OR email LIKE ?
            """,
            (pattern, pattern, pattern, pattern)
        ).fetchall()

        conn.close()

        return [Employee._row_to_obj(r) for r in rows]

    @staticmethod
    def update(
            emp_id: int,
            department_id: int,
            first_name: str,
            last_name: str,
            email: str,
            phone: str,
            position: str,
            photo_path: str,
            hire_date: str,
            contract_end_date: str,
            status: str,
            salary: float = 0.0
    ) -> bool:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            UPDATE Employee SET
                department_id=?,
                first_name=?,
                last_name=?,
                email=?,
                phone=?,
                position=?,
                photo_path=?,
                hire_date=?,
                contract_end_date=?,
                status=?,
                salary=?
            WHERE employee_id=?
            """,
            (
                department_id,
                first_name,
                last_name,
                email,
                phone,
                position,
                photo_path,  # ✅ كان ناقص
                hire_date,
                contract_end_date,
                status,
                salary,
                emp_id
            )
        )

        conn.commit()
        affected_rows = cursor.rowcount
        conn.close()

        return affected_rows > 0

    @staticmethod
    def delete(emp_id: int) -> bool:

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "DELETE FROM Employee WHERE employee_id=?",
            (emp_id,)
        )

        conn.commit()
        affected_rows = cursor.rowcount
        conn.close()

        return affected_rows > 0
