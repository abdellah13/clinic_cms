# reset_admin_password.py
from clinic_cms import create_app, db
from clinic_cms.models import User
from werkzeug.security import generate_password_hash

app = create_app()

def reset_admin_password():
    with app.app_context():
        admin_user = User.query.filter_by(username='admin').first()
        if admin_user:
            admin_user.password_hash = generate_password_hash("CHAFI123456")  # كلمة المرور الجديدة
            db.session.commit()
            print("✔ تم إعادة تعيين كلمة مرور Admin بنجاح")
            print("📧 email:", admin_user.email)
            print("🔑 password: CHAFI123456")
        else:
            print("❌ لم يتم العثور على مستخدم Admin")

if __name__ == '__main__':
    reset_admin_password()
