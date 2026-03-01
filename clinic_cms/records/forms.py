from flask_wtf import FlaskForm
from wtforms import TextAreaField, SubmitField, SelectField, FileField
from wtforms.validators import DataRequired, Length
from flask_wtf.file import FileAllowed
from clinic_cms.models import User, Role

class MedicalRecordForm(FlaskForm):
    patient = SelectField('المريض', coerce=int, validators=[DataRequired()])
    diagnosis = TextAreaField('التشخيص', validators=[Length(max=500)])
    notes = TextAreaField('ملاحظات الطبيب', validators=[Length(max=1000)])
    prescription = TextAreaField('الوصفة الطبية', validators=[Length(max=1000)])
    submit = SubmitField('حفظ السجل')

    def __init__(self, *args, **kwargs):
        super(MedicalRecordForm, self).__init__(*args, **kwargs)
        # Populate patient choices
        patients = User.query.join(User.role).filter(Role.name == 'Patient').all()
        self.patient.choices = [(p.id, f"{p.first_name} {p.last_name} ({p.username})") for p in patients]

class FileAttachmentForm(FlaskForm):
    file = FileField('ملف مرفق', validators=[FileAllowed(['jpg', 'png', 'pdf', 'jpeg'], 'الرجاء اختيار ملف صورة أو PDF.')])
    submit = SubmitField('رفع الملف')
