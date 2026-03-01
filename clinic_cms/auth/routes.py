from flask import render_template, url_for, flash, redirect, request, Blueprint
from flask_login import login_user, current_user, logout_user
from clinic_cms import db
from clinic_cms.models import User, Role
from clinic_cms.auth.forms import RegistrationForm, LoginForm
from clinic_cms.utils import log_activity

auth = Blueprint('auth', __name__)

# ==========================
# تسجيل الدخول
# ==========================
@auth.route("/login", methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.home'))

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()

        # ✅ التحقق الصحيح من كلمة المرور
        if user and user.check_password(form.password.data):
            login_user(user, remember=form.remember.data)
            log_activity('USER_LOGIN_SUCCESS', user.id, f"User logged in: {user.email}")
            flash(f'مرحباً بك، {user.first_name}!', 'success')
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('main.home'))
        else:
            log_activity('USER_LOGIN_FAILURE', details=f"Failed login: {form.email.data}")
            flash('فشل تسجيل الدخول. تحقق من البريد وكلمة المرور.', 'danger')

    return render_template('auth/login.html', title='تسجيل الدخول', form=form)

# ==========================
# تسجيل حساب جديد
# ==========================
@auth.route("/register", methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.home'))

    form = RegistrationForm()
    if form.validate_on_submit():
        role = Role.query.filter_by(name=form.role.data).first()
        if not role:
            flash('الدور المحدد غير صالح.', 'danger')
            return redirect(url_for('auth.register'))

        user = User(
            username=form.username.data,
            email=form.email.data,
            first_name=form.first_name.data,
            last_name=form.last_name.data,
            role=role
        )

        # ✅ تخزين كلمة المرور بالطريقة الصحيحة
        user.set_password(form.password.data)

        db.session.add(user)
        db.session.commit()

        log_activity('USER_REGISTERED', user.id, f"New user registered: {user.email}, Role: {user.role.name}")
        flash('تم إنشاء حسابك بنجاح! يمكنك الآن تسجيل الدخول.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('auth/register.html', title='تسجيل حساب جديد', form=form)

# ==========================
# تسجيل الخروج
# ==========================
@auth.route("/logout")
def logout():
    if current_user.is_authenticated:
        log_activity('USER_LOGOUT', current_user.id, f"User logged out: {current_user.email}")
    logout_user()
    flash('تم تسجيل الخروج بنجاح.', 'info')
    return redirect(url_for('main.home'))
