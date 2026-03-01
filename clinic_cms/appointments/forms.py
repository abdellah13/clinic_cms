from flask_wtf import FlaskForm
from wtforms import SelectField, TextAreaField, SubmitField, DateTimeLocalField
from wtforms.validators import DataRequired, Length, ValidationError
from clinic_cms.models import User, Role
from datetime import datetime


class AppointmentForm(FlaskForm):
    doctor = SelectField(
        'الطبيب',
        coerce=int,
        validators=[DataRequired(message='الرجاء اختيار طبيب من القائمة')]
    )

    start_time = DateTimeLocalField(
        'وقت البدء',
        format='%Y-%m-%dT%H:%M',
        validators=[DataRequired(message='يرجى تحديد وقت البدء')]
    )

    end_time = DateTimeLocalField(
        'وقت الانتهاء',
        format='%Y-%m-%dT%H:%M',
        validators=[DataRequired(message='يرجى تحديد وقت الانتهاء')]
    )

    reason = TextAreaField(
        'سبب الحجز',
        validators=[DataRequired(), Length(min=10, max=500)]
    )

    submit = SubmitField('حجز الموعد')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # جلب الأطباء فقط
        doctors = User.query.join(Role).filter(Role.name == 'Doctor').all()

        # إضافة خيار افتراضي في البداية + الأطباء
        self.doctor.choices = [(0, '— اختر الطبيب —')] + [
            (d.id, f"{d.first_name} {d.last_name}") for d in doctors
        ]

    # التأكد أن المستخدم اختار طبيب وليس الخيار الافتراضي
    def validate_doctor(self, field):
        if field.data == 0:
            raise ValidationError('الرجاء اختيار طبيب من القائمة')

    def validate_start_time(self, field):
        if field.data < datetime.now():
            raise ValidationError('لا يمكن حجز موعد في الماضي')

    def validate_end_time(self, field):
        if field.data <= self.start_time.data:
            raise ValidationError('يجب أن يكون وقت الانتهاء بعد وقت البدء')


class AppointmentAdminForm(FlaskForm):
    status = SelectField(
        'الحالة',
        choices=[
            ('Pending', 'معلق'),
            ('Confirmed', 'مؤكد'),
            ('Rejected', 'مرفوض'),
            ('Completed', 'مكتمل')
        ],
        validators=[DataRequired()]
    )
    admin_notes = TextAreaField('ملاحظات الإدارة', validators=[Length(max=500)])
    submit = SubmitField('تحديث الموعد')




