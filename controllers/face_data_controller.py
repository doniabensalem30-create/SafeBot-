from models.face_data import FaceData

class FaceDataController:

    @staticmethod
    def create(employee_id:int, face_encoding:str, image_path:str, created_at:str=None) -> dict:
        if not employee_id:
            return {"success": False, "message": "Employee ID is required"}
        face = FaceData.create(employee_id, face_encoding, image_path, created_at)
        return {
            "success": True,
            "message": f"Face data created for Employee {employee_id}",
            "data": face
        }


    @staticmethod
    def list_all() -> dict:
        faces = FaceData.get_all()
        return {"success": True, "count": len(faces), "data": faces}


    @staticmethod
    def get(face_id:int) -> dict:
        face = FaceData.get_by_id(face_id)
        if not face:
            return {"success": False, "message": "Face data not found"}
        return {"success": True, "data": face}


    @staticmethod
    def update(face_id:int, employee_id:int=None, face_encoding:str=None, image_path:str=None, created_at:str=None) -> dict:
        ok = FaceData.update(face_id, employee_id, face_encoding, image_path, created_at)
        if not ok:
            return {"success": False, "message": "Face data not found or no changes"}
        return {"success": True, "message": f"Face data {face_id} updated successfully"}


    @staticmethod
    def delete(face_id:int) -> dict:
        ok = FaceData.delete(face_id)
        if not ok:
            return {"success": False, "message": "Face data not found"}
        return {"success": True, "message": f"Face data {face_id} deleted successfully"}


    @staticmethod
    def search(keyword:str) -> dict:
        if not keyword.strip():
            return {"success": False, "message": "Keyword required"}
        result = FaceData.search(keyword.strip())
        return {"success": True, "count": len(result), "data": result}
