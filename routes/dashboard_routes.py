from flask import Blueprint, render_template
from flask_login import login_required, current_user
from models.employee import Employee
from models.leave import LeaveRequest

dash_bp = Blueprint('dash', __name__)

@dash_bp.route('/')
@login_required
def dashboard():
    total_emps = Employee.query.count()
    pending_leaves = LeaveRequest.query.filter_by(status='Pending').count()
    # Mock data for active and open positions for the UI
    active_rate = 96.4 
    open_positions = 18
    return render_template('dashboard.html', total_emps=total_emps, pending_leaves=pending_leaves, active_rate=active_rate, open_positions=open_positions)

# Placeholders for UI-only requested views
@dash_bp.route('/attendance')
@login_required
def attendance():
    return render_template('attendance.html')

@dash_bp.route('/payroll')
@login_required
def payroll():
    return render_template('payroll.html')

@dash_bp.route('/recruitment')
@login_required
def recruitment():
    return render_template('recruitment.html')

@dash_bp.route('/reports')
@login_required
def reports():
    return render_template('reports.html')

@dash_bp.route('/settings')
@login_required
def settings():
    return render_template('settings.html')