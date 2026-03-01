from flask_mail import Message
from flask import current_app
from datetime import datetime


def send_notification_email(recipient_email, subject, body):
    """
    Sends an email notification.
    يعمل بشكل آمن، مع محاكاة الإرسال في بيئة التطوير
    """
    from clinic_cms import mail

    msg = Message(
        subject,
        sender=current_app.config.get('MAIL_USERNAME', 'no-reply@example.com'),
        recipients=[recipient_email]
    )
    msg.body = body

    try:
        # mail.send(msg)  # فعّلها فقط في الإنتاج
        print(f"Simulated email sent to {recipient_email}: {subject}")
        return True
    except Exception as e:
        print(f"Error sending email to {recipient_email}: {e}")
        return False


def create_system_notification(user_id, message, type):
    """
    Creates a system notification in the database.
    """
    from clinic_cms import db
    from clinic_cms.models import Notification

    notification = Notification(
        user_id=user_id,
        message=message,
        type=type
    )
    db.session.add(notification)
    db.session.commit()


def check_appointment_conflict(doctor_id, start_time, end_time, appointment_id=None):
    """
    Checks for scheduling conflicts for a doctor.
    """
    from clinic_cms.models import Appointment

    query = Appointment.query.filter(
        Appointment.doctor_id == doctor_id,
        Appointment.status.in_(["Confirmed", "Pending"]),
        Appointment.start_time < end_time,
        Appointment.end_time > start_time
    )

    if appointment_id:
        query = query.filter(Appointment.id != appointment_id)

    return query.first() is not None


def log_activity(action, user_id=None, details=None, ip_address=None):
    """
    Logs an action in the AuditLog table.
    """
    from clinic_cms import db
    from clinic_cms.models import AuditLog

    log = AuditLog(
        user_id=user_id,
        action=action,
        details=details,
        ip_address=ip_address,
        timestamp=datetime.utcnow()
    )
    db.session.add(log)
    db.session.commit()
