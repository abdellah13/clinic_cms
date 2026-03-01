from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, BooleanField, SelectField
from wtforms.validators import DataRequired, Length, EqualTo, ValidationError
from clinic_cms.models import User

# ==========================
# نموذج تسجيل حساب جديد
# ==========================
class RegistrationForm(FlaskForm):
    username = StringField(
        'اسم المستخدم',
        validators=[DataRequired(), Length(min=2, max=20)]
    )

    email = StringField(
        'البريد الإلكتروني',
        validators=[DataRequired(), Length(min=5, max=120)]
    )

    first_name = StringField(
        'الاسم الأول',
        validators=[DataRequired(), Length(min=2, max=100)]
    )

    last_name = StringField(
        'الاسم الأخير',
        validators=[DataRequired(), Length(min=2, max=100)]
    )

    password = PasswordField('كلمة المرور', validators=[DataRequired()])

    confirm_password = PasswordField(
        'تأكيد كلمة المرور',
        validators=[DataRequired(), EqualTo('password')]
    )

    role = SelectField(
        'الدور',
        choices=[
            ('Customer', 'مريض'),
            ('Doctor', 'طبيب'),
            ('Nurse', 'مساعد'),
            ('Receptionist', 'استقبال'),
            ('Admin', 'مشرف')
        ],
        validators=[DataRequired()]
    )

    submit = SubmitField('إنشاء حساب')

    # ==========================
    # تحقق من اسم المستخدم
    # ==========================
    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('اسم المستخدم هذا مستخدم بالفعل.')

    # ==========================
    # تحقق من البريد الإلكتروني
    # ==========================
    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('البريد الإلكتروني هذا مستخدم بالفعل.')


# ==========================
# نموذج تسجيل الدخول
# ==========================
class LoginForm(FlaskForm):
    email = StringField(
        'البريد الإلكتروني',
        validators=[DataRequired(), Length(min=5, max=120)]
    )

    password = PasswordField('كلمة المرور', validators=[DataRequired()])
    remember = BooleanField('تذكرني')
    submit = SubmitField('تسجيل الدخول')
