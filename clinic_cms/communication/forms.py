# clinic_cms/communication/forms.py
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, SubmitField
from wtforms.validators import DataRequired, Length, ValidationError
from clinic_cms.models import User, Role

class MessageForm(FlaskForm):
    recipient = SelectField('المستلم', coerce=int, validators=[DataRequired(message="الرجاء اختيار المستلم")])
    subject = StringField('الموضوع', validators=[DataRequired(), Length(min=5, max=100)])
    body = TextAreaField('نص الرسالة', validators=[DataRequired(), Length(min=10)])
    submit = SubmitField('إرسال الرسالة')

    def __init__(self, current_user, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # المستلمين حسب الدور
        if current_user.role.name == 'Patient':
            allowed_roles = ['Admin', 'Staff']
            users = User.query.join(Role).filter(Role.name.in_(allowed_roles)).all()
        elif current_user.role.name in ['Admin', 'Staff']:
            users = User.query.filter(User.id != current_user.id).all()
        else:  # Doctor
            allowed_roles = ['Admin', 'Staff', 'Doctor']
            users = User.query.join(Role).filter(Role.name.in_(allowed_roles), User.id != current_user.id).all()
        # افتراضي + إضافة المستخدمين
        self.recipient.choices = [(0, '-- اختر المستلم --')] + [(u.id, f"{u.first_name} {u.last_name} ({u.role.name})") for u in users]

    # منع القيمة الافتراضية
    def validate_recipient(self, field):
        if field.data == 0:
            raise ValidationError("الرجاء اختيار مستلم صحيح")
