from flask import Blueprint, render_template
from flask_login import login_required, current_user
from models.employee import db, Employee
from models.leave import LeaveRequest
from sqlalchemy import func
from datetime import datetime

dash_bp = Blueprint('dash', __name__)

@dash_bp.route('/')
@login_required
def dashboard():
    total_emps = Employee.query.count()
    pending_leaves = LeaveRequest.query.filter_by(status='Pending').count()
    
    today = datetime.utcnow().date()
    on_leave_today = LeaveRequest.query.filter(
        LeaveRequest.status == 'Approved',
        LeaveRequest.start_date <= today,
        LeaveRequest.end_date >= today
    ).count()
    
    active_rate = 100.0
    if total_emps > 0:
        active_rate = round(((total_emps - on_leave_today) / total_emps) * 100, 1)

    dept_data = db.session.query(Employee.department, func.count(Employee.id)).group_by(Employee.department).all()
    dept_labels = [d[0] for d in dept_data]
    dept_counts = [d[1] for d in dept_data]

    growth_data = db.session.query(func.date_format(Employee.created_at, '%b'), func.count(Employee.id)).group_by(func.date_format(Employee.created_at, '%b')).order_by(func.min(Employee.created_at)).all()
    growth_labels = [g[0] for g in growth_data]
    
    growth_counts = []
    current_sum = 0
    for g in growth_data:
        current_sum += g[1]
        growth_counts.append(current_sum)

    return render_template('dashboard.html', 
                           total_emps=total_emps, 
                           pending_leaves=pending_leaves, 
                           active_rate=active_rate, 
                           dept_labels=dept_labels, 
                           dept_counts=dept_counts,
                           growth_labels=growth_labels,
                           growth_counts=growth_counts)

@dash_bp.route('/attendance')
@login_required
def attendance():
    return render_template('attendance.html')

@dash_bp.route('/reports')
@login_required
def reports():
    return render_template('reports.html')

@dash_bp.route('/settings')
@login_required
def settings():
    return render_template('settings.html')