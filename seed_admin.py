from clinic_cms import create_app, db
from clinic_cms.models import User, Role

app = create_app()

def seed_admin():
    with app.app_context():
        # التأكد من وجود دور Admin
        admin_role = Role.query.filter_by(name='Admin').first()
        if not admin_role:
            admin_role = Role(name='Admin')
            db.session.add(admin_role)
            db.session.commit()
            print("✔ تم إنشاء دور Admin")

        # التأكد من عدم وجود مستخدم Admin مسبقًا
        admin_user = User.query.filter_by(email="admin@clinic_chafi.com").first()
        if not admin_user:
            admin_user = User(
                username="admin",
                email="admin@clinic_chafi.com",
                first_name="Admin",
                last_name="User",
                role=admin_role,
                is_active=True
            )
            # <-- استخدام set_password من User
            admin_user.set_password("CHAFI123456")

            db.session.add(admin_user)
            db.session.commit()
            print("✔ تم إنشاء مستخدم Admin بنجاح")
            print("📧 email: admin@clinic_chafi.com")
            print("🔑 password: CHAFI123456")
        else:
            print("ℹ مستخدم Admin موجود مسبقاً")

if __name__ == "__main__":
    seed_admin()
