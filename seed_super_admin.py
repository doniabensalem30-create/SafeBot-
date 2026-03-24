from models.admin import Admin

def seed_super_admin():
    admins = Admin.get_all()
    if len(admins) == 0:
        # ما فماش admins → نخلقوا super admin
        admin = Admin.create(
            username="admin",
            password="change_me",
            email="admin@safebot.com",
            role="super_admin"
        )
        print("Super Admin created:", admin)
    else:
        print("Admins already exist")

if __name__ == "__main__":
    seed_super_admin()
