from flask import render_template, Blueprint, redirect, url_for, flash, request
from flask_login import login_required, current_user
from clinic_cms.decorators import role_required
from clinic_cms.dashboard_utils import get_admin_dashboard_stats
from clinic_cms.models import AuditLog, User, Appointment, Role
from clinic_cms import db

admin = Blueprint('admin', __name__)

# ===============================
# لوحة تحكم الإدارة
# ===============================
@admin.route("/dashboard")
@login_required
@role_required('Admin')
def dashboard():
    stats = get_admin_dashboard_stats()
    return render_template('admin/dashboard.html', title='لوحة تحكم الإدارة', stats=stats)

# ===============================
# إدارة المستخدمين
# ===============================
@admin.route("/manage_users")
@login_required
@role_required('Admin')
def manage_users():
    users = User.query.all()
    return render_template('admin/manage_users.html', title='إدارة المستخدمين', users=users)

# ===============================
# تعديل مستخدم
# ===============================
@admin.route("/edit_user/<int:user_id>", methods=["GET", "POST"])
@login_required
@role_required('Admin')
def edit_user(user_id):
    user = User.query.get_or_404(user_id)
    roles = Role.query.all()

    if request.method == "POST":
        user.first_name = request.form.get("first_name")
        user.last_name = request.form.get("last_name")
        user.username = request.form.get("username")
        user.email = request.form.get("email")
        user.role_id = int(request.form.get("role_id"))

        # لا تقم أبداً بإعادة تسجيل الدخول
        db.session.commit()
        flash("تم تعديل المستخدم بنجاح ✅", "success")
        return redirect(url_for("admin.manage_users"))

    return render_template("admin/edit_user.html", title="تعديل مستخدم", user=user, roles=roles)

# ===============================
# إضافة مريض جديد
# ===============================
@admin.route("/create_patient", methods=["GET", "POST"])
@login_required
@role_required('Admin')
def create_patient():
    if request.method == "POST":
        first_name = request.form.get("first_name")
        last_name = request.form.get("last_name")
        national_id = request.form.get("national_id")
        phone = request.form.get("phone")

        existing_user = User.query.filter_by(username=national_id).first()
        if existing_user:
            flash("رقم البطاقة الوطنية موجود مسبقًا.", "danger")
            return redirect(url_for("admin.create_patient"))

        patient_role = Role.query.filter_by(name="Patient").first()
        if not patient_role:
            flash("دور Patient غير موجود.", "danger")
            return redirect(url_for("admin.dashboard"))

        email = f"{national_id}@clinic.local"
        password = national_id

        new_patient = User(
            first_name=first_name,
            last_name=last_name,
            username=national_id,
            email=email,
            phone=phone,
            role_id=patient_role.id
        )
        new_patient.set_password(password)

        db.session.add(new_patient)
        db.session.commit()

        flash("تم تسجيل المريض بنجاح ✅", "success")
        return redirect(url_for("admin.manage_users"))

    return render_template("admin/create_patient.html", title="إضافة مريض جديد")

# ===============================
# قائمة المواعيد
# ===============================
@admin.route("/appointments")
@login_required
@role_required('Admin')
def admin_appointments():
    appointments = Appointment.query.order_by(Appointment.start_time.desc()).all()
    return render_template("admin/appointments.html", title="قائمة المواعيد", appointments=appointments)

# ===============================
# السجلات الطبية – قائمة المرضى
# ===============================
@admin.route("/medical-records")
@login_required
@role_required('Admin')
def medical_records_patients():
    patients = User.query.join(User.role).filter_by(name='Patient').all()
    return render_template('admin/medical_records_patients.html', title='السجلات الطبية للمرضى', patients=patients)

# ===============================
# سجل النشاطات
# ===============================
@admin.route("/audit_logs")
@login_required
@role_required('Admin')
def audit_logs():
    logs = AuditLog.query.order_by(AuditLog.timestamp.desc()).limit(100).all()
    return render_template('admin/audit_logs.html', title='سجل النشاطات', logs=logs)

# ===============================
# حذف مستخدم
# ===============================
@admin.route("/delete_user/<int:user_id>", methods=["POST"])
@login_required
@role_required('Admin')
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash("لا يمكنك حذف حسابك الخاص.", "danger")
        return redirect(url_for("admin.manage_users"))

    try:
        db.session.delete(user)
        db.session.commit()
        flash(f"تم حذف المستخدم {user.get_full_name()} بنجاح.", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"حدث خطأ أثناء الحذف: {str(e)}", "danger")

    return redirect(url_for("admin.manage_users"))
