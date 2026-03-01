from flask import redirect, url_for, flash
from flask_login import current_user
from functools import wraps

def role_required(role_name):
    """
    Decorator to restrict access to a route based on the user's role.
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                flash('الرجاء تسجيل الدخول للوصول إلى هذه الصفحة.', 'info')
                return redirect(url_for('auth.login'))
            
            if current_user.role.name != role_name:
                flash('ليس لديك الصلاحية للوصول إلى هذه الصفحة.', 'danger')
                return redirect(url_for('main.home'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def roles_required(roles):
    """
    Decorator to restrict access to a route based on a list of allowed roles.
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                flash('الرجاء تسجيل الدخول للوصول إلى هذه الصفحة.', 'info')
                return redirect(url_for('auth.login'))
            
            if current_user.role.name not in roles:
                flash('ليس لديك الصلاحية للوصول إلى هذه الصفحة.', 'danger')
                return redirect(url_for('main.home'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator
