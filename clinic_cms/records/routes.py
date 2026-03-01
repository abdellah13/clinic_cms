from flask import render_template, url_for, flash, redirect, request, Blueprint, current_app, send_from_directory
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from clinic_cms import db
from clinic_cms.models import MedicalRecord, FileAttachment, User
from clinic_cms.records.forms import MedicalRecordForm, FileAttachmentForm
from clinic_cms.decorators import roles_required
from clinic_cms.utils import log_activity
import os
import uuid

records = Blueprint('records', __name__)

# ===============================
# صلاحية الملفات المسموح بها
# ===============================
def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ['jpg', 'png', 'pdf', 'jpeg']

# ===============================
# قائمة سجلات مريض معين
# ===============================
@records.route("/patient/<int:patient_id>")
@login_required
@roles_required(['Admin', 'Doctor', 'Staff', 'Patient'])
def patient_records(patient_id):
    patient = User.query.get_or_404(patient_id)

    if patient.role.name != 'Patient':
        flash('المستخدم المحدد ليس مريضاً.', 'danger')
        return redirect(url_for('main.home'))

    # المريض يمكنه رؤية سجلاته فقط
    if current_user.role.name == 'Patient' and current_user.id != patient_id:
        flash('ليس لديك صلاحية عرض هذا السجل.', 'danger')
        return redirect(url_for('main.home'))

    records_list = MedicalRecord.query.filter_by(patient_id=patient_id).order_by(MedicalRecord.record_date.desc()).all()
    return render_template(
        'records/patient_records.html',
        title=f'السجلات الطبية لـ {patient.first_name}',
        patient=patient,
        records=records_list
    )

# ===============================
# إنشاء سجل طبي جديد
# ===============================
@records.route("/new/<int:patient_id>", methods=['GET', 'POST'])
@login_required
@roles_required(['Admin', 'Doctor', 'Staff'])
def new_record(patient_id):
    patient = User.query.get_or_404(patient_id)

    if patient.role.name != 'Patient':
        flash('المستخدم المحدد ليس مريضاً.', 'danger')
        return redirect(url_for('main.home'))

    form = MedicalRecordForm()
    # ضبط المريض مسبقاً في الفورم
    form.patient.choices = [(patient.id, f"{patient.first_name} {patient.last_name} ({patient.username})")]
    form.patient.data = patient.id

    if form.validate_on_submit():
        record = MedicalRecord(
            patient_id=patient.id,
            doctor_id=current_user.id if current_user.role.name == 'Doctor' else None,
            diagnosis=form.diagnosis.data,
            notes=form.notes.data,
            prescription=form.prescription.data
        )
        db.session.add(record)
        db.session.commit()

        log_activity('MEDICAL_RECORD_CREATED', current_user.id, f"تم إنشاء سجل طبي للمريض ID: {patient.id}")
        flash('تم إنشاء السجل الطبي بنجاح.', 'success')
        return redirect(url_for('records.patient_records', patient_id=patient.id))

    return render_template(
        'records/create_record.html',
        title='إنشاء سجل طبي جديد',
        form=form,
        patient=patient
    )

# ===============================
# عرض تفاصيل سجل طبي
# ===============================
@records.route("/view/<int:record_id>")
@login_required
def view_record(record_id):
    record = MedicalRecord.query.get_or_404(record_id)

    # المريض يمكنه رؤية سجله فقط
    if current_user.role.name == 'Patient' and current_user.id != record.patient_id:
        flash('ليس لديك صلاحية عرض هذا السجل.', 'danger')
        return redirect(url_for('main.home'))

    attachment_form = FileAttachmentForm()
    return render_template(
        'records/view_record.html',
        title='عرض السجل الطبي',
        record=record,
        attachment_form=attachment_form
    )

# ===============================
# رفع مرفق للسجل الطبي
# ===============================
@records.route("/upload/<int:record_id>", methods=['POST'])
@login_required
@roles_required(['Admin', 'Doctor', 'Staff'])
def upload_attachment(record_id):
    record = MedicalRecord.query.get_or_404(record_id)
    form = FileAttachmentForm()

    if form.validate_on_submit():
        file = form.file.data
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            unique_filename = str(uuid.uuid4()) + '_' + filename
            file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], unique_filename)

            file.save(file_path)

            attachment = FileAttachment(
                record_id=record.id,
                file_path=unique_filename,
                file_name=filename,
                file_type=file.mimetype,
                uploaded_by_id=current_user.id
            )
            db.session.add(attachment)
            db.session.commit()
            log_activity('FILE_UPLOADED', current_user.id, f"تم رفع ملف للسجل ID: {record.id}, Filename: {unique_filename}")
            flash('تم رفع الملف بنجاح.', 'success')
        else:
            flash('فشل رفع الملف. نوع الملف غير مسموح به.', 'danger')

    return redirect(url_for('records.view_record', record_id=record.id))

# ===============================
# تحميل مرفق من السجل الطبي
# ===============================
@records.route("/download/<int:attachment_id>")
@login_required
def download_attachment(attachment_id):
    attachment = FileAttachment.query.get_or_404(attachment_id)
    record = MedicalRecord.query.get_or_404(attachment.record_id)

    if current_user.role.name == 'Patient' and current_user.id != record.patient_id:
        flash('ليس لديك صلاحية الوصول إلى هذا الملف.', 'danger')
        return redirect(url_for('main.home'))

    file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], attachment.file_path)
    if not os.path.exists(file_path):
        flash('الملف المطلوب غير موجود على الخادم.', 'danger')
        return redirect(url_for('records.view_record', record_id=record.id))

    log_activity('FILE_DOWNLOADED', current_user.id, f"تم تحميل الملف: {attachment.file_name} للسجل ID: {record.id}")

    return send_from_directory(
        current_app.config['UPLOAD_FOLDER'],
        attachment.file_path,
        as_attachment=True,
        download_name=attachment.file_name
    )

