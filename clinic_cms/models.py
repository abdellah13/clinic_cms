from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from clinic_cms import db, login_manager

# ===========================
# User loader
# ===========================
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# ===========================
# Role
# ===========================
class Role(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(20), unique=True, nullable=False)
    users = db.relationship('User', backref='role', lazy=True)

    def __repr__(self):
        return f"Role('{self.name}')"


# ===========================
# User
# ===========================
class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(20), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    joined_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=True)
    role_id = db.Column(db.Integer, db.ForeignKey('role.id'), nullable=False)

    _national_id = None
    _phone = None

    @property
    def national_id(self):
        return self._national_id

    @national_id.setter
    def national_id(self, value):
        self._national_id = value

    @property
    def phone(self):
        return self._phone

    @phone.setter
    def phone(self, value):
        self._phone = value

    # Relationships
    appointments_as_patient = db.relationship(
        'Appointment',
        foreign_keys='Appointment.patient_id',
        backref='patient',
        lazy=True
    )

    appointments_as_doctor = db.relationship(
        'Appointment',
        foreign_keys='Appointment.doctor_id',
        backref='doctor',
        lazy=True
    )

    tasks_assigned = db.relationship(
        'Task',
        foreign_keys='Task.assigned_to_id',
        backref='assigned_to',
        lazy=True
    )

    tasks_created = db.relationship(
        'Task',
        foreign_keys='Task.assigned_by_id',
        backref='assigned_by',
        lazy=True
    )

    sent_messages = db.relationship(
        'Message',
        foreign_keys='Message.sender_id',
        backref='sender',
        lazy=True
    )

    received_messages = db.relationship(
        'Message',
        foreign_keys='Message.recipient_id',
        backref='recipient',
        lazy=True
    )

    notifications = db.relationship('Notification', backref='user', lazy=True)

    audit_logs = db.relationship(
        'AuditLog',
        foreign_keys='AuditLog.user_id',
        backref='user_log',
        lazy=True
    )

    prescriptions_as_patient = db.relationship(
        'Prescription',
        foreign_keys='Prescription.patient_id',
        back_populates='patient',
        lazy=True
    )

    prescriptions_as_doctor = db.relationship(
        'Prescription',
        foreign_keys='Prescription.doctor_id',
        back_populates='doctor',
        lazy=True
    )

    medical_records = db.relationship(
        'MedicalRecord',
        foreign_keys='MedicalRecord.patient_id',
        backref='patient',
        lazy=True
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def get_full_name(self):
        return f"{self.first_name} {self.last_name}"

    def has_role(self, role_name):
        return self.role.name == role_name if self.role else False

    @property
    def unread_notifications(self):
        return [n for n in self.notifications if not n.is_read]

    def __repr__(self):
        return f"User('{self.username}', '{self.email}', Role: {self.role.name}')"


# ===========================
# Appointment
# ===========================
class Appointment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    start_time = db.Column(db.DateTime, nullable=False)
    end_time = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(20), nullable=False, default='Pending')
    reason = db.Column(db.Text, nullable=False)
    admin_notes = db.Column(db.Text)


# ===========================
# Task
# ===========================
class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    assigned_to_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    assigned_by_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    status = db.Column(db.String(20), default='Pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    due_date = db.Column(db.DateTime, nullable=True)


# ===========================
# Message
# ===========================
class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    recipient_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    subject = db.Column(db.String(100), nullable=False)
    body = db.Column(db.Text, nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=True)


# ===========================
# Notification
# ===========================
class Notification(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    message = db.Column(db.Text, nullable=False)
    type = db.Column(db.String(50), nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=True)


# ===========================
# Audit Log
# ===========================
class AuditLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    action = db.Column(db.String(100), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, nullable=True)
    details = db.Column(db.Text)
    ip_address = db.Column(db.String(45))


# ===========================
# Medical Record
# ===========================
class MedicalRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    diagnosis = db.Column(db.Text, nullable=False)
    notes = db.Column(db.Text)
    prescription = db.Column(db.Text)
    record_date = db.Column(db.DateTime, default=datetime.utcnow)

    attachments = db.relationship(
        'FileAttachment',
        backref='record',
        lazy=True,
        cascade="all, delete-orphan"
    )


# ===========================
# File Attachment
# ===========================
class FileAttachment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    record_id = db.Column(db.Integer, db.ForeignKey('medical_record.id'), nullable=False)
    file_path = db.Column(db.String(255), nullable=False)
    file_name = db.Column(db.String(255), nullable=False)
    file_type = db.Column(db.String(100))
    uploaded_by_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)


# ===========================
# Prescription
# ===========================
class Prescription(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    medication = db.Column(db.Text, nullable=False)
    dosage = db.Column(db.Text)
    instructions = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    patient = db.relationship(
        'User',
        foreign_keys=[patient_id],
        back_populates='prescriptions_as_patient'
    )

    doctor = db.relationship(
        'User',
        foreign_keys=[doctor_id],
        back_populates='prescriptions_as_doctor'
    )

    def __repr__(self):
        return f"Prescription(Patient={self.patient_id}, Doctor={self.doctor_id})"
