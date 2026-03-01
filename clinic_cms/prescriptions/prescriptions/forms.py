from flask_wtf import FlaskForm
from wtforms import SelectField, TextAreaField, SubmitField
from wtforms.validators import DataRequired


class PrescriptionForm(FlaskForm):
    patient = SelectField("المريض", coerce=int, validators=[DataRequired()])
    medication = TextAreaField("الدواء", validators=[DataRequired()])
    dosage = TextAreaField("الجرعة", validators=[DataRequired()])
    notes = TextAreaField("ملاحظات")
    submit = SubmitField("حفظ الوصفة")
