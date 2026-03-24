from controllers.employee_controller import EmployeeController
from controllers.rfid_controller import RFIDController
import time
import serial

# اتصل بـ Arduino
arduino = serial.Serial('COM4', 9600, timeout=2)
time.sleep(2)
ARDUINO_CONNECTED = True

def read_rfid(timeout_sec=5):
    """Read RFID card from Arduino"""
    if not ARDUINO_CONNECTED:
        return None

    start_time = time.time()
    while time.time() - start_time < timeout_sec:
        if arduino.in_waiting > 0:
            return arduino.readline().decode().strip()
    return None

def show_menu():
    print("\nEmployee Management")
    print("1. Create Employee + Scan RFID")
    print("2. List Employees")
    print("3. Search Employee")
    print("4. Get Employee by ID")
    print("5. Update Employee")
    print("6. Delete Employee")
    print("0. Exit")

# -------------------
# CRUD Functions
# -------------------

def create_employee():
    first_name = input("First Name: ")
    last_name = input("Last Name: ")
    email = input("Email: ")
    phone = input("Phone: ")
    position = input("Position: ")
    department_id = input("Department ID (optional): ") or None
    hire_date = input("Hire Date (YYYY-MM-DD, optional): ") or None
    contract_end_date = input("Contract End Date (YYYY-MM-DD, optional): ") or None
    salary = input("Salary (optional): ") or 0

    # 👇 نرسل string فارغة بدل None
    photo_path = ""

    rfid_uid = read_rfid()
    if not rfid_uid:
        print("Employee creation cancelled (no RFID scanned)")
        return

    # إنشاء الموظف
    result = EmployeeController.create(
        first_name=first_name,
        last_name=last_name,
        email=email,
        phone=phone,
        position=position,
        department_id=department_id,
        hire_date=hire_date,
        contract_end_date=contract_end_date,
        status="active",
        salary=float(salary),
        photo_path=photo_path
    )

    if not result["success"]:
        print(result["message"])
        return

    emp_id = result["data"].employee_id

    # ربط البطاقة بالموظف
    rfid_result = RFIDController.assign_card(
        employee_id=emp_id,
        rfid_uid=rfid_uid
    )
    print(f"Employee created: {first_name} {last_name} (ID: {emp_id})")
    print(rfid_result["message"])

def list_employees():
    result = EmployeeController.list_all()
    if not result["success"] or not result["data"]:
        print("No employees found.")
        return
    for emp in result["data"]:
        print(emp)

def search_employee():
    keyword = input("Enter keyword: ")
    result = EmployeeController.search(keyword)
    if not result["success"] or not result["data"]:
        print("No results found.")
        return
    print(f"Found {len(result['data'])} result(s):")
    for emp in result["data"]:
        print(emp)

def get_employee():
    employee_id = input("Enter Employee ID: ")
    result = EmployeeController.get(employee_id)
    if result["success"] and result["data"]:
        print(result["data"])
    else:
        print(result["message"])

def update_employee():
    employee_id = input("Employee ID: ")
    first_name = input("First Name: ")
    last_name = input("Last Name: ")
    email = input("Email: ")
    phone = input("Phone: ")
    position = input("Position: ")
    department_id = input("Department ID (optional): ") or None
    hire_date = input("Hire Date (YYYY-MM-DD, optional): ") or None
    contract_end_date = input("Contract End Date (YYYY-MM-DD, optional): ") or None
    status = input("Status (active/inactive, optional): ") or "active"
    salary = input("Salary (optional): ") or 0

    # 👇 photo_path default string
    photo_path = ""

    result = EmployeeController.update(
        employee_id=employee_id,
        first_name=first_name,
        last_name=last_name,
        email=email,
        phone=phone,
        position=position,
        department_id=department_id,
        hire_date=hire_date,
        contract_end_date=contract_end_date,
        status=status,
        salary=float(salary),
        photo_path=photo_path
    )
    print(result["message"])

def delete_employee():
    emp_id = input("Employee ID: ")
    result = EmployeeController.delete(emp_id)
    print(result["message"])

# -------------------
# Main loop
# -------------------

def main():
    while True:
        show_menu()
        choice = input("Choose option: ")

        if choice == "1":
            create_employee()
        elif choice == "2":
            list_employees()
        elif choice == "3":
            search_employee()
        elif choice == "4":
            get_employee()
        elif choice == "5":
            update_employee()
        elif choice == "6":
            delete_employee()
        elif choice == "0":
            break
        else:
            print("Invalid choice")

if __name__ == "__main__":
    main()
