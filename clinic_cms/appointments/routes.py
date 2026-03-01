# clinic_cms/appointments/routes.py

from flask import Blueprint, render_template, flash, redirect, url_for, request, jsonify
from flask_login import login_required, current_user
from clinic_cms import db
from clinic_cms.models import Appointment, User, Message, Notification
from clinic_cms.appointments.forms import AppointmentForm, AppointmentAdminForm
from clinic_cms.decorators import role_required
from clinic_cms.utils import (
    create_system_notification,
    send_notification_email,
    check_appointment_conflict
)

# ======================
# تعريف Blueprint
# ======================
appointments = Blueprint('appointments', __name__)

# ======================
# حجز موعد (زبون)
# ======================
@appointments.route("/book", methods=["GET", "POST"])
@login_required
@role_required("Customer")  # تم تعديل الدور هنا
def book_appointment():
    form = AppointmentForm()
    if form.validate_on_submit():
        if check_appointment_conflict(
            form.doctor.data,
            form.start_time.data,
            form.end_time.data
        ):
            flash("هناك تعارض في المواعيد.", "danger")
            return render_template(
                "appointments/book_appointment.html",
                title="حجز موعد",
                form=form
            )

        appointment = Appointment(
            patient_id=current_user.id,
            doctor_id=form.doctor.data,
            start_time=form.start_time.data,
            end_time=form.end_time.data,
            reason=form.reason.data,
            status="Pending"
        )
        db.session.add(appointment)
        db.session.commit()

        flash("تم إرسال طلب الحجز بنجاح.", "success")
        return redirect(url_for("appointments.my_appointments"))

    return render_template(
        "appointments/book_appointment.html",
        title="حجز موعد",
        form=form
    )

# ======================
# مواعيدي
# ======================
@appointments.route("/my_appointments")
@login_required
def my_appointments():
    if current_user.role.name == "Customer":  # تم تعديل الدور هنا
        appointments_list = Appointment.query.filter_by(
            patient_id=current_user.id
        ).order_by(Appointment.start_time.desc()).all()
    elif current_user.role.name == "Doctor":
        appointments_list = Appointment.query.filter_by(
            doctor_id=current_user.id
        ).order_by(Appointment.start_time.desc()).all()
    else:  # Admin / Staff
        appointments_list = Appointment.query.order_by(
            Appointment.start_time.desc()
        ).all()

    return render_template(
        "appointments/my_appointments.html",
        title="مواعيدي",
        appointments=appointments_list
    )

# ======================
# إدارة موعد واحد (Admin)
# ======================
@appointments.route("/manage/<int:appointment_id>", methods=["GET", "POST"])
@login_required
@role_required("Admin")
def manage_appointment(appointment_id):
    appointment = Appointment.query.get_or_404(appointment_id)
    form = AppointmentAdminForm()

    if form.validate_on_submit():
        new_status = form.status.data

        if new_status == "Confirmed" and appointment.status != "Confirmed":
            if check_appointment_conflict(
                appointment.doctor_id,
                appointment.start_time,
                appointment.end_time,
                appointment_id
            ):
                flash("تعارض في المواعيد.", "danger")
                return render_template(
                    "appointments/manage_appointment.html",
                    title="إدارة موعد",
                    appointment=appointment,
                    form=form
                )

        appointment.status = new_status
        appointment.admin_notes = form.admin_notes.data
        db.session.commit()

        patient = User.query.get(appointment.patient_id)
        doctor = User.query.get(appointment.doctor_id)

        message = f"تم تحديث حالة موعدك مع د. {doctor.last_name} إلى {new_status}"
        create_system_notification(patient.id, message, "appointment")
        send_notification_email(patient.email, "تحديث حالة الموعد", message)

        flash("تم تحديث الموعد بنجاح.", "success")
        return redirect(url_for("appointments.my_appointments"))

    form.status.data = appointment.status
    form.admin_notes.data = appointment.admin_notes

    return render_template(
        "appointments/manage_appointment.html",
        title="إدارة موعد",
        appointment=appointment,
        form=form
    )

# ======================
# إدارة جميع المواعيد (Admin)
# ======================
@appointments.route("/manage_all")
@login_required
@role_required("Admin")
def manage_all_appointments():
    appointments_list = Appointment.query.order_by(
        Appointment.start_time.desc()
    ).all()

    return render_template(
        "appointments/manage_appointments.html",
        title="إدارة جميع المواعيد",
        appointments=appointments_list
    )

# ======================
# صفحة تقويم المواعيد
# ======================
@appointments.route("/calendar")
@login_required
def calendar_page():
    # ✅ تعليم الرسائل كمقروءة عند فتح التقويم
    Message.query.filter_by(
        recipient_id=current_user.id,
        is_read=False
    ).update({"is_read": True})

    # ✅ تعليم الإشعارات كمقروءة عند فتح التقويم
    Notification.query.filter_by(
        user_id=current_user.id,
        is_read=False
    ).update({"is_read": True})

    db.session.commit()
    form = AppointmentForm()
    return render_template(
        "calendar.html",
        title="تقويم المواعيد",
        form=form
    )

# ======================
# API تقويم المواعيد
# ======================
@appointments.route("/api/calendar/appointments")
@login_required
def calendar_appointments():
    appointments_list = Appointment.query.all()
    events = []

    for a in appointments_list:
        events.append({
            "title": f"موعد - {a.patient.first_name}",
            "start": a.start_time.isoformat(),
            "end": a.end_time.isoformat(),
        })

    return jsonify(events)








   



