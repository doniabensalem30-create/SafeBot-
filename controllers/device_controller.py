from models.device import Device

class DeviceController:


    @staticmethod
    def create(device_name, location="", ip_address="", status=""):
        if not device_name.strip():
            return {"success": False, "message": "Device name is required"}

        device = Device.create(
            device_name=device_name.strip(),
            location=location.strip(),
            ip_address=ip_address.strip(),
            status=status.strip()
        )

        return {
            "success": True,
            "message": f"Device '{device.device_name}' created successfully",
            "data": device
        }


    @staticmethod
    def list_all():
        devices = Device.get_all()
        return {
            "success": True,
            "count": len(devices),
            "data": devices
        }


    @staticmethod
    def get(device_id):
        device = Device.get_by_id(device_id)
        if not device:
            return {"success": False, "message": "Device not found"}
        return {"success": True, "data": device}


    @staticmethod
    def update(device_id, device_name=None, location=None, ip_address=None, status=None):
        ok = Device.update(device_id, device_name, location, ip_address, status)
        if not ok:
            return {"success": False, "message": "Device not found or no changes"}
        return {"success": True, "message": f"Device {device_id} updated successfully"}


    @staticmethod
    def delete(device_id):
        ok = Device.delete(device_id)
        if not ok:
            return {"success": False, "message": "Device not found"}
        return {"success": True, "message": f"Device {device_id} deleted successfully"}


    @staticmethod
    def search(keyword):
        if not keyword.strip():
            return {"success": False, "message": "Keyword required"}
        result = Device.search(keyword.strip())
        return {"success": True, "count": len(result), "data": result}
