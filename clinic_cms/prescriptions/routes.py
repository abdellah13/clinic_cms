# clinic_cms/prescriptions/routes.py

from flask import render_template, request
from flask_login import login_required, current_user
from . import prescriptions_bp
from .. import db
from ..models import User, Prescription, Role


# =========================
# قائمة كل الوصفات
# =========================
@prescriptions_bp.route('/prescriptions')
@login_required
def prescriptions_list():
    # إذا كان المستخدم Admin أو Doctor، يرى كل الوصفات
    if current_user.has_role('Admin') or current_user.has_role('Doctor'):
        prescriptions = Prescription.query.order_by(Prescription.created_at.desc()).all()
    else:
        # الزبون يرى وصفاته فقط
        prescriptions = Prescription.query.filter_by(
            patient_id=current_user.id
        ).order_by(Prescription.created_at.desc()).all()

    return render_template('prescriptions/prescriptions.html', prescriptions=prescriptions)


# =========================
# إنشاء وصفة جديدة (Admin/Doctor فقط)
# =========================
@prescriptions_bp.route('/prescriptions/create', methods=['GET', 'POST'])
@login_required
def create_prescription():
    # فقط Admin أو Doctor
    if not (current_user.has_role('Admin') or current_user.has_role('Doctor')):
        return "غير مسموح", 403

    # جلب الزبائن (Customer)
    patients = User.query.filter(User.role.has(name='Customer')).all()

    # جلب الأطباء
    doctors = User.query.filter(User.role.has(name='Doctor')).all()

    if request.method == 'POST':
        patient_id = int(request.form['patient_id'])
        doctor_id = int(request.form['doctor_id'])
        medication = request.form['medication'].strip()
        dosage = request.form['dosage'].strip()
        instructions = request.form['instructions'].strip()

        if not medication:
            return render_template(
                'prescriptions/create_prescription.html',
                patients=patients,
                doctors=doctors,
                error="حقل الدواء مطلوب"
            )

        new_prescription = Prescription(
            patient_id=patient_id,
            doctor_id=doctor_id,
            medication=medication,
            dosage=dosage,
            instructions=instructions
        )

        db.session.add(new_prescription)
        db.session.commit()

        return render_template(
            'prescriptions/create_prescription.html',
            patients=patients,
            doctors=doctors,
            success="تم إنشاء الوصفة بنجاح"
        )

    return render_template(
        'prescriptions/create_prescription.html',
        patients=patients,
        doctors=doctors
    )


# =========================
# عرض وصفة محددة
# =========================
@prescriptions_bp.route('/prescriptions/view/<int:id>')
@login_required
def view_prescription(id):
    prescription = Prescription.query.get_or_404(id)

    # الزبون لا يرى إلا وصفاته
    if current_user.has_role('Customer') and prescription.patient_id != current_user.id:
        return "غير مسموح بالوصول إلى هذه الوصفة", 403

    return render_template(
        'prescriptions/view_prescription.html',
        prescription=prescription
    )
