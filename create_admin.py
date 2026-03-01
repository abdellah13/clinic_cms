# create_admin.py
from clinic_cms import create_app, db
from clinic_cms.models import User, Role
from werkzeug.security import generate_password_hash

app = create_app()

def create_admin():
    with app.app_context():
        # الحصول على دور Admin أو إنشاؤه إذا لم يوجد
        admin_role = Role.query.filter_by(name='Admin').first()
        if not admin_role:
            admin_role = Role(name='Admin')
            db.session.add(admin_role)
            db.session.commit()
            print("✔ تم إنشاء دور Admin")

        # التحقق من وجود مستخدم Admin
        admin_user = User.query.filter_by(username='admin').first()
        if not admin_user:
            hashed_password = generate_password_hash("CHAFI123456")  # استخدم werkzeug
            admin_user = User(
                username="admin",
                email="admin@clinic_chafi.com",
                first_name="Admin",
                last_name="User",
                password_hash=hashed_password,
                role=admin_role,
                is_active=True
            )
            db.session.add(admin_user)
            db.session.commit()
            print("✔ تم إنشاء مستخدم Admin بنجاح")
            print("📧 email: admin@clinic_chafi.com")
            print("🔑 password: CHAFI123456")
        else:
            print("ℹ مستخدم Admin موجود مسبقاً")

if __name__ == '__main__':
    create_admin()
