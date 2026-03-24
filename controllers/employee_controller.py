from AI.face_attendance import PHOTOS_DIR
from models.Employee import Employee
from models.face_data import FaceData
import os,shutil
import cv2,dlib,numpy as np

PHOTOS_DIR=os.path.join(os.path.dirname(os.path.realpath(__file__)), "photos")
MODELS_DIR=os.path.join(os.path.dirname(os.path.realpath(__file__)), "models")
SHAPE_PATH = os.path.join(MODELS_DIR, "shape_predictor_68_face_landmarks.dat")
FACE_PATH   = os.path.join(MODELS_DIR, "dlib_face_recognition_resnet_model_v1.dat")

def _encode_photos(image_path):
    img=cv2.imread(image_path)
    if img is None:
        return None,"dlib model not found"
    detector = dlib.get_frontal_face_detector()
    predictor = dlib.shape_predictor(SHAPE_PATH)
    face_rec=dlib.face_recognition_model_v1(SHAPE_PATH)
    rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    rects = detector(rgb, 1)
    if len(rects)==0:
        return None,"No face detected"

    if len(rects)>1:
        return None,"Multiple faces detected"

    shape = predictor(rgb, rects[0])
    enc= face_rec.compute_face_descriptor(rgb, shape,num_features=3)
    enc_str=",".join(f"{v:.6f}" for v in np.array(enc))
    return enc_str,None

class EmployeeController:

    @staticmethod
    def create(
        first_name: str,
        last_name: str,
        email: str = "",
        phone: str = "",
        position: str = "",
        department_id: int = None,
        hire_date: str = None,
        contract_end_date: str = None,
        status: str = "active",
        salary: float = 0.0,
        photo_path: str = None,
    ) -> dict:

        if not first_name.strip() or not last_name.strip():
            return {
                "success": False,
                "message": "First Name and Last Name are required"
            }


        emp = Employee.create(
            first_name=first_name.strip(),
            last_name=last_name.strip(),
            email=email.strip(),
            phone=phone.strip(),
            position=position.strip(),

            department_id=int(department_id) if department_id else None,
            hire_date=hire_date or None,
            contract_end_date=contract_end_date or None,
            status=status.strip() or "active",
            salary=float(salary),
            photo_path=photo_path.strip(),
        )
        if not emp:
            return {"success": False, "message": "Failed to create employee"}

        result={
            "success": True,
            "message": f"Employee '{emp}' created (ID:{emp.employee_id}).",
            "data":emp,
            "face_status":None
        }



    # ✅ LIST ALL
    @staticmethod
    def list_all() -> dict:
        employees = Employee.get_all()

        return {
            "success": True,
            "data": employees,
            "count": len(employees)
        }

    # ✅ GET BY ID
    @staticmethod
    def get(emp_id: int) -> dict:
        try:
            emp_id = int(emp_id)
        except ValueError:
            return {"success": False, "message": "Invalid Employee ID"}

        emp = Employee.get_by_id(emp_id)

        if not emp:
            return {"success": False, "message": "Employee not found"}

        return {"success": True, "data": emp}

    # ✅ SEARCH
    @staticmethod
    def search(keyword: str) -> dict:
        if not keyword.strip():
            return {
                "success": False,
                "message": "Search keyword cannot be empty"
            }

        result = Employee.search(keyword.strip())

        return {
            "success": True,
            "data": result,
            "count": len(result)
        }

    # ✅ UPDATE
    @staticmethod
    def update(
        emp_id: int,
        first_name: str,
        last_name: str,
        email: str = "",
        phone: str = "",
        position: str = "",
        department_id: int = None,
        hire_date: str = None,
        contract_end_date: str = None,
        status: str = "active",
        salary: float = 0.0,
    photo_path=None) -> dict:

        try:
            emp_id = int(emp_id)
        except ValueError:
            return {"success": False, "message": "Invalid Employee ID"}

        if not first_name.strip() or not last_name.strip():
            return {
                "success": False,
                "message": "First Name and Last Name are required"
            }

        ok = Employee.update(
            emp_id=emp_id,
            department_id=int(department_id) if department_id else None,
            first_name=first_name.strip(),
            last_name=last_name.strip(),
            email=email.strip(),
            phone=phone.strip(),
            position=position.strip(),
            hire_date=hire_date or None,
            contract_end_date=contract_end_date or None,
            status=status.strip() or "active",
            salary=float(salary),
            photo_path=photo_path
        )

        if not ok:
            return {"success": False, "message": "Employee not found"}

        return {
            "success": True,
            "message": f"Employee {emp_id} updated successfully"
        }

    # ✅ DELETE
    @staticmethod
    def delete(emp_id: int) -> dict:
        try:
            emp_id = int(emp_id)
        except ValueError:
            return {"success": False, "message": "Invalid Employee ID"}

        ok = Employee.delete(emp_id)

        if not ok:
            return {
                "success": False,
                "message": "Employee not found"
            }

        return {
            "success": True,
            "message": f"Employee {emp_id} deleted successfully"
        }
