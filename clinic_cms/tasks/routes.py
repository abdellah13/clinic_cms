from flask import render_template, url_for, flash, redirect, request, Blueprint
from flask_login import login_required, current_user
from clinic_cms import db
from clinic_cms.models import Task, User
from clinic_cms.tasks.forms import TaskForm, TaskStatusForm
from clinic_cms.decorators import roles_required
from clinic_cms.utils import create_system_notification, send_notification_email

tasks = Blueprint('tasks', __name__)

@tasks.route("/new", methods=['GET', 'POST'])
@login_required
@roles_required(['Admin', 'Staff'])
def new_task():
    form = TaskForm()
    if form.validate_on_submit():
        task = Task(title=form.title.data,
                    description=form.description.data,
                    assigned_to_id=form.assigned_to.data,
                    assigned_by_id=current_user.id,
                    due_date=form.due_date.data,
                    status=form.status.data)
        db.session.add(task)
        db.session.commit()
        
        # Add notification logic for the assigned user
        assigned_user = User.query.get(form.assigned_to.data)
        notification_message = f"تم تعيين مهمة جديدة لك: {form.title.data}."
        create_system_notification(assigned_user.id, notification_message, 'task_assigned')
        send_notification_email(assigned_user.email, "مهمة جديدة", notification_message)
        
        flash('تم إنشاء المهمة بنجاح.', 'success')
        return redirect(url_for('tasks.list_tasks'))
        
    return render_template('tasks/create_task.html', title='إنشاء مهمة جديدة', form=form)

@tasks.route("/list")
@login_required
def list_tasks():
    if current_user.role.name in ['Admin', 'Staff']:
        # Admin and Staff see all tasks
        tasks_list = Task.query.order_by(Task.created_at.desc()).all()
    elif current_user.role.name == 'Doctor':
        # Doctors see tasks assigned to them
        tasks_list = Task.query.filter_by(assigned_to_id=current_user.id).order_by(Task.created_at.desc()).all()
    else:
        # Patients do not have access to tasks
        flash('ليس لديك صلاحية الوصول إلى المهام.', 'danger')
        return redirect(url_for('main.home'))
        
    return render_template('tasks/list_tasks.html', title='قائمة المهام', tasks=tasks_list)

@tasks.route("/update/<int:task_id>", methods=['GET', 'POST'])
@login_required
def update_task(task_id):
    task = Task.query.get_or_404(task_id)
    
    # Only the assigned user, the creator, or an Admin/Staff can update the task
    if current_user.id != task.assigned_to_id and current_user.id != task.assigned_by_id and current_user.role.name not in ['Admin', 'Staff']:
        flash('ليس لديك صلاحية تحديث هذه المهمة.', 'danger')
        return redirect(url_for('tasks.list_tasks'))

    form = TaskForm(obj=task)
    
    if form.validate_on_submit():
        task.title = form.title.data
        task.description = form.description.data
        task.assigned_to_id = form.assigned_to.data
        task.due_date = form.due_date.data
        task.status = form.status.data
        db.session.commit()
        flash('تم تحديث المهمة بنجاح.', 'success')
        return redirect(url_for('tasks.list_tasks'))
    
    elif request.method == 'GET':
        # Populate form fields from the task object
        form.title.data = task.title
        form.description.data = task.description
        form.assigned_to.data = task.assigned_to_id
        form.due_date.data = task.due_date
        form.status.data = task.status
        
    return render_template('tasks/create_task.html', title='تحديث المهمة', form=form, task=task)

@tasks.route("/status/<int:task_id>", methods=['POST'])
@login_required
def update_task_status(task_id):
    task = Task.query.get_or_404(task_id)
    
    # Only the assigned user or an Admin/Staff can update the status
    if current_user.id != task.assigned_to_id and current_user.role.name not in ['Admin', 'Staff']:
        flash('ليس لديك صلاحية تحديث حالة هذه المهمة.', 'danger')
        return redirect(url_for('tasks.list_tasks'))

    form = TaskStatusForm()
    if form.validate_on_submit():
        task.status = form.status.data
        db.session.commit()
        flash('تم تحديث حالة المهمة بنجاح.', 'success')
    else:
        flash('فشل تحديث حالة المهمة.', 'danger')
        
    return redirect(url_for('tasks.list_tasks'))
