from clinic_cms.models import Appointment, Task, Message, User, Role
from clinic_cms import db
from sqlalchemy import func

def get_admin_dashboard_stats():
    """
    Calculates key statistics for the Admin Dashboard.
    """
    stats = {}
    
    # User Counts
    stats['total_users'] = User.query.count()
    roles = Role.query.all()
    for role in roles:
        stats[f'total_{role.name.lower()}s'] = User.query.filter_by(role=role).count()
        
    # Appointment Stats
    stats['total_appointments'] = Appointment.query.count()
    stats['pending_appointments'] = Appointment.query.filter_by(status='Pending').count()
    stats['confirmed_appointments'] = Appointment.query.filter_by(status='Confirmed').count()
    stats['completed_appointments'] = Appointment.query.filter_by(status='Completed').count()
    
    # Task Stats
    stats['total_tasks'] = Task.query.count()
    stats['pending_tasks'] = Task.query.filter_by(status='Pending').count()
    stats['in_progress_tasks'] = Task.query.filter_by(status='In Progress').count()
    stats['done_tasks'] = Task.query.filter_by(status='Done').count()
    
    # Communication Stats
    stats['unread_messages'] = Message.query.filter_by(is_read=False).count()
    
    return stats

def get_patient_dashboard_stats(patient_id):
    """
    Calculates key statistics for the Patient Dashboard.
    """
    stats = {}
    
    # Appointment Stats
    stats['total_appointments'] = Appointment.query.filter_by(patient_id=patient_id).count()
    stats['pending_appointments'] = Appointment.query.filter_by(patient_id=patient_id, status='Pending').count()
    stats['confirmed_appointments'] = Appointment.query.filter_by(patient_id=patient_id, status='Confirmed').count()
    
    # Communication Stats
    stats['unread_messages'] = Message.query.filter_by(recipient_id=patient_id, is_read=False).count()
    
    return stats

def get_doctor_dashboard_stats(doctor_id):
    """
    Calculates key statistics for the Doctor Dashboard.
    """
    stats = {}
    
    # Appointment Stats
    stats['total_appointments'] = Appointment.query.filter_by(doctor_id=doctor_id).count()
    stats['confirmed_appointments'] = Appointment.query.filter_by(doctor_id=doctor_id, status='Confirmed').count()
    stats['completed_appointments'] = Appointment.query.filter_by(doctor_id=doctor_id, status='Completed').count()
    
    # Task Stats
    stats['assigned_tasks'] = Task.query.filter_by(assigned_to_id=doctor_id).count()
    stats['pending_tasks'] = Task.query.filter_by(assigned_to_id=doctor_id, status='Pending').count()
    
    # Communication Stats
    stats['unread_messages'] = Message.query.filter_by(recipient_id=doctor_id, is_read=False).count()
    
    return stats

def get_staff_dashboard_stats(staff_id):
    """
    Calculates key statistics for the Staff Dashboard.
    """
    stats = {}
    
    # Appointment Stats (Staff manages all)
    stats['pending_appointments'] = Appointment.query.filter_by(status='Pending').count()
    
    # Task Stats
    stats['assigned_tasks'] = Task.query.filter_by(assigned_to_id=staff_id).count()
    stats['pending_tasks'] = Task.query.filter_by(assigned_to_id=staff_id, status='Pending').count()
    
    # Communication Stats
    stats['unread_messages'] = Message.query.filter_by(recipient_id=staff_id, is_read=False).count()
    
    return stats
