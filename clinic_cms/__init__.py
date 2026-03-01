# clinic_cms/__init__.py
from flask import Flask, redirect, url_for, request, session
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_login import LoginManager, login_required, current_user
from flask_migrate import Migrate
from flask_mail import Mail
import os

# =========================
# ⚡ تعريف _ لتجنب UndefinedError بعد إزالة Babel
# =========================
def _(text):
    return text

# =========================
# Initialize extensions
# =========================
db = SQLAlchemy()
bcrypt = Bcrypt()
login_manager = LoginManager()
migrate = Migrate()
mail = Mail()

# =========================
# Configure login manager
# =========================
login_manager.login_view = 'auth.login'
login_manager.login_message_category = 'info'
login_manager.login_message = _('الرجاء تسجيل الدخول للوصول إلى هذه الصفحة.')

# =========================
# Application Factory
# =========================
def create_app(config_class=None):
    app = Flask(__name__)

    # Load configuration
    if config_class is None:
        from .config import Config
        app.config.from_object(Config)
    else:
        app.config.from_object(config_class)

    # =========================
    # Initialize extensions with app
    # =========================
    db.init_app(app)
    bcrypt.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)
    mail.init_app(app)

    # =========================
    # Create upload directory if not exists
    # =========================
    upload_folder = app.config.get('UPLOAD_FOLDER', 'uploads')
    os.makedirs(upload_folder, exist_ok=True)

    # =========================
    # Context processor لإرسال عدد الرسائل والإشعارات + _
    # =========================
    from clinic_cms.models import Message, Notification

    @app.context_processor
    def inject_globals():
        if current_user.is_authenticated:
            try:
                unread_messages_count = Message.query.filter_by(
                    recipient_id=current_user.id,
                    is_read=False
                ).count()

                unread_notifications = Notification.query.filter_by(
                    user_id=current_user.id,
                    is_read=False
                ).order_by(Notification.created_at.desc()).all()

                unread_notifications_count = len(unread_notifications)
            except Exception:
                unread_messages_count = 0
                unread_notifications_count = 0
                unread_notifications = []
        else:
            unread_messages_count = 0
            unread_notifications_count = 0
            unread_notifications = []

        return dict(
            unread_messages_count=unread_messages_count,
            unread_notifications_count=unread_notifications_count,
            unread_notifications=unread_notifications,
            _=_   # إرسال _ لجميع القوالب
        )

    # =========================
    # Import and register Blueprints
    # =========================
    import clinic_cms.auth.routes as auth_routes
    import clinic_cms.main.routes as main_routes
    import clinic_cms.appointments.routes as appointments_routes
    import clinic_cms.tasks.routes as tasks_routes
    import clinic_cms.communication.routes as communication_routes
    import clinic_cms.records.routes as records_routes
    import clinic_cms.admin.routes as admin_routes
    from clinic_cms.prescriptions import prescriptions_bp

    app.register_blueprint(auth_routes.auth, url_prefix='/auth')
    app.register_blueprint(main_routes.main)
    app.register_blueprint(appointments_routes.appointments, url_prefix='/appointments')
    app.register_blueprint(tasks_routes.tasks, url_prefix='/tasks')
    app.register_blueprint(communication_routes.communication, url_prefix='/communication')
    app.register_blueprint(records_routes.records, url_prefix='/records')
    app.register_blueprint(admin_routes.admin, url_prefix='/admin')
    app.register_blueprint(prescriptions_bp, url_prefix='/prescriptions')

    # =========================
    # Route لتغيير اللغة
    # =========================
    @app.route('/set_language', methods=['POST'])
    def set_language():
        lang = request.form.get('lang', 'ar')
        if lang in ['ar', 'en']:
            session['lang'] = lang
        return redirect(request.referrer or url_for('main.home'))

    # =========================
    # Route مباشر لتقويم المواعيد
    # =========================
    @app.route('/calendar')
    @login_required
    def calendar_page_root():
        return appointments_routes.appointments.view_functions['calendar_page']()

    return app

















