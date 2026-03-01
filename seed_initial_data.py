# seed_initial_data.py
from clinic_cms import create_app, db, bcrypt
from clinic_cms.models import User, Role
from werkzeug.security import generate_password_hash
from sqlalchemy.exc import IntegrityError

app = create_app()

def seed_roles_and_admin():
    with app.app_context():
        # ---------------------------
        # 1️⃣ إضافة الأدوار الأساسية
        # ---------------------------
        roles_to_add = ["Admin", "Customer", "Doctor", "Nurse", "Receptionist"]
        for role_name in roles_to_add:
            if not Role.query.filter_by(name=role_name).first():
                new_role = Role(name=role_name)
                db.session.add(new_role)
        db.session.commit()
        print("✔ تم إضافة جميع الأدوار الأساسية بنجاح")

        # ---------------------------
        # 2️⃣ إضافة مستخدم Admin إذا لم يكن موجودًا
        # ---------------------------
        admin_role = Role.query.filter_by(name='Admin').first()
        admin_user = User.query.filter_by(username='admin').first()
        if not admin_user:
            hashed_password = generate_password_hash("CHAFI123456")
            admin_user = User(
                username='admin',
                email='admin@clinic_chafi.com',
                first_name='Clinic',
                last_name='Admin',
                password_hash=hashed_password,
                role=admin_role,
                is_active=True
            )
            db.session.add(admin_user)
            try:
                db.session.commit()
                print("✔ تم إنشاء مستخدم Admin بنجاح")
                print("📧 email:", admin_user.email)
                print("🔑 password: CHAFI123456")
            except IntegrityError:
                db.session.rollback()
                print("ℹ مستخدم Admin موجود مسبقاً")
        else:
            print("ℹ مستخدم Admin موجود مسبقاً")

if __name__ == "__main__":
    seed_roles_and_admin()
