from flask import Blueprint, render_template, request, redirect, url_for, session
from flask_login import login_required, current_user
from clinic_cms.models import Appointment, Message, User
from clinic_cms import db

# ======================
# تعريف Blueprint للصفحة الرئيسية
# ======================
main = Blueprint('main', __name__)

# ======================
# الصفحة الرئيسية
# ======================
@main.route("/")
def home():
    return render_template("main/home.html", title="الرئيسية")

# ======================
# لوحة تحكم المريض
# ======================
@main.route("/patient/dashboard")
@login_required
def patient_dashboard():
    # عدد المواعيد المؤكدة
    confirmed_appointments = Appointment.query.filter_by(
        patient_id=current_user.id,
        status='Confirmed'
    ).count()

    # عدد المواعيد المعلقة
    pending_appointments = Appointment.query.filter_by(
        patient_id=current_user.id,
        status='Pending'
    ).count()

    # عدد الرسائل غير المقروءة
    unread_messages = Message.query.filter_by(
        recipient_id=current_user.id,
        is_read=False
    ).count()

    stats = {
        'confirmed_appointments': confirmed_appointments,
        'pending_appointments': pending_appointments,
        'unread_messages': unread_messages,
        'unread_notifications': 0
    }

    return render_template(
        'main/patient_dashboard.html',
        title='لوحة تحكم المريض',
        stats=stats
    )

# ======================
# صفحات عامة
# ======================
@main.route("/about")
def about():
    return render_template("main/about.html", title="من نحن")

@main.route("/privacy")
def privacy():
    return render_template("main/privacy.html", title="سياسة الخصوصية")

@main.route("/terms")
def terms():
    return render_template("main/terms.html", title="شروط الاستخدام")

@main.route("/contact")
def contact():
    return render_template("main/contact.html", title="تواصل معنا")

# ======================
# تغيير اللغة
# ======================
@main.route("/set_language", methods=["POST"])
def set_language():
    lang = request.form.get("lang")
    if lang in ['ar', 'en']:
        session['lang'] = lang
    return redirect(request.referrer or url_for('main.home'))



