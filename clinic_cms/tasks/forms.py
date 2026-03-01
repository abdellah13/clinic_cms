from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, SubmitField, DateTimeLocalField
from wtforms.validators import DataRequired, Length
from clinic_cms.models import User, Role
from datetime import datetime

class TaskForm(FlaskForm):
    title = StringField('عنوان المهمة', validators=[DataRequired(), Length(min=5, max=100)])
    description = TextAreaField('وصف المهمة', validators=[DataRequired(), Length(min=10)])
    assigned_to = SelectField('تعيين إلى', coerce=int, validators=[DataRequired()])
    due_date = DateTimeLocalField('تاريخ الاستحقاق', format='%Y-%m-%dT%H:%M', validators=[DataRequired()])
    status = SelectField('الحالة', choices=[('Pending', 'معلق'), ('In Progress', 'قيد التنفيذ'), ('Done', 'مكتمل')], validators=[DataRequired()])
    submit = SubmitField('حفظ المهمة')

    def __init__(self, *args, **kwargs):
        super(TaskForm, self).__init__(*args, **kwargs)
        # Populate assigned_to choices with all users except Patients
        allowed_roles = ['Admin', 'Doctor', 'Staff']
        users = User.query.join(User.role).filter(Role.name.in_(allowed_roles)).all()
        self.assigned_to.choices = [(u.id, f"{u.first_name} {u.last_name} ({u.role.name})") for u in users]

class TaskStatusForm(FlaskForm):
    status = SelectField('الحالة', choices=[('Pending', 'معلق'), ('In Progress', 'قيد التنفيذ'), ('Done', 'مكتمل')], validators=[DataRequired()])
    submit = SubmitField('تحديث الحالة')
