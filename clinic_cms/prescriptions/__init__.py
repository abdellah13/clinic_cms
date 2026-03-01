from flask import Blueprint

# تعريف الـ Blueprint
prescriptions_bp = Blueprint(
    'prescriptions',   # اسم الـ Blueprint
    __name__,
    template_folder='templates'
)

# استيراد routes بعد تعريف Blueprint
from . import routes
