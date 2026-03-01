from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from clinic_cms import db
from clinic_cms.models import User, Message, Notification
from clinic_cms.utils import create_system_notification, send_notification_email

# =========================
# تعريف Blueprint
# =========================
communication = Blueprint('communication', __name__)

# =========================
# إنشاء رسالة جديدة
# =========================
@communication.route("/messages/new", methods=["GET", "POST"])
@login_required
def new_message():
    users = User.query.filter(User.id != current_user.id).all()  # جميع المستخدمين باستثناء المستخدم الحالي

    if request.method == "POST":
        recipient_id = int(request.form['recipient_id'])
        subject = request.form['subject'].strip()
        body = request.form['body'].strip()

        if not subject or not body:
            flash("الموضوع ومحتوى الرسالة مطلوبان", "danger")
            return render_template("communication/new_message.html", users=users)

        message = Message(
            sender_id=current_user.id,
            recipient_id=recipient_id,
            subject=subject,
            body=body
        )
        db.session.add(message)
        db.session.commit()

        # إنشاء إشعار للمستلم
        create_system_notification(recipient_id, f"لديك رسالة جديدة من {current_user.get_full_name()}", "message")
        send_notification_email(
            User.query.get(recipient_id).email,
            "رسالة جديدة",
            f"لديك رسالة جديدة من {current_user.get_full_name()}"
        )

        flash("تم إرسال الرسالة بنجاح", "success")
        return redirect(url_for("communication.sent_messages"))

    return render_template("communication/new_message.html", users=users)

# =========================
# صندوق الوارد (Inbox)
# =========================
@communication.route("/messages/inbox")
@login_required
def inbox():
    messages = Message.query.filter_by(recipient_id=current_user.id).order_by(Message.created_at.desc()).all()
    return render_template("communication/inbox.html", messages=messages, title="صندوق الوارد")

# =========================
# صندوق الرسائل المرسلة (Sent)
# =========================
@communication.route("/messages/sent")
@login_required
def sent_messages():
    messages = Message.query.filter_by(sender_id=current_user.id).order_by(Message.created_at.desc()).all()
    return render_template("communication/sent.html", messages=messages, title="الرسائل المرسلة")

# =========================
# عرض رسالة محددة
# =========================
@communication.route("/messages/view/<int:message_id>")
@login_required
def view_message(message_id):
    message = Message.query.get_or_404(message_id)

    # فقط المرسل أو المستلم يمكنهم مشاهدة الرسالة
    if message.sender_id != current_user.id and message.recipient_id != current_user.id:
        return "غير مسموح بالوصول إلى هذه الرسالة", 403

    # تعليم الرسالة كمقروءة إذا كان المستخدم هو المستلم
    if message.recipient_id == current_user.id and not message.is_read:
        message.is_read = True
        db.session.commit()

    return render_template("communication/view_message.html", message=message)

# =========================
# الرد على رسالة
# =========================
@communication.route("/messages/reply/<int:message_id>", methods=["GET", "POST"])
@login_required
def reply_message(message_id):
    original = Message.query.get_or_404(message_id)

    # فقط المرسل أو المستلم يمكنهم الرد
    if original.sender_id != current_user.id and original.recipient_id != current_user.id:
        return "غير مسموح بالوصول إلى هذه الرسالة", 403

    recipient = User.query.get(original.sender_id if current_user.id == original.recipient_id else original.recipient_id)
    if request.method == "POST":
        subject = request.form['subject'].strip()
        body = request.form['body'].strip()

        if not body:
            flash("محتوى الرسالة مطلوب", "danger")
            return render_template("communication/reply_message.html", recipient=recipient, original=original)

        reply = Message(
            sender_id=current_user.id,
            recipient_id=recipient.id,
            subject=subject if subject else f"رد: {original.subject}",
            body=body
        )
        db.session.add(reply)
        db.session.commit()

        # إشعار المستلم
        create_system_notification(recipient.id, f"لديك رسالة جديدة من {current_user.get_full_name()}", "message")
        send_notification_email(
            recipient.email,
            "رسالة جديدة",
            f"لديك رسالة جديدة من {current_user.get_full_name()}"
        )

        flash("تم إرسال الرد بنجاح", "success")
        return redirect(url_for("communication.sent_messages"))

    return render_template("communication/reply_message.html", recipient=recipient, original=original)


