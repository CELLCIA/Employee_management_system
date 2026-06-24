from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from utils.permissions import role_required
from models.leave import db, LeaveRequest
from models.employee import Employee
from datetime import datetime

leave_bp = Blueprint('leave', __name__, url_prefix='/leave')

@leave_bp.route('/', methods=['GET'])
@login_required
def leave_management():
    view_type = request.args.get('view')
    
    if current_user.role.name == 'Admin':
        # Admin sees everything
        requests = LeaveRequest.query.order_by(LeaveRequest.created_at.desc()).all()
    elif current_user.role.name == 'HR':
        if view_type == 'my_data':
            # HR sees only their own data
            requests = LeaveRequest.query.filter_by(name=current_user.username).order_by(LeaveRequest.created_at.desc()).all()
        else:
            # HR sees ONLY Employee team data (Hides other HR leaves)
            requests = LeaveRequest.query.filter(LeaveRequest.department != 'HR').order_by(LeaveRequest.created_at.desc()).all()
    else:
        # Employees see only their own data
        requests = LeaveRequest.query.filter_by(name=current_user.username).order_by(LeaveRequest.created_at.desc()).all()
        
    return render_template('leave_management.html', requests=requests, view_type=view_type)

@leave_bp.route('/apply', methods=['POST'])
@login_required
def apply_leave():
    emp_id = request.form.get('emp_id')
    name = request.form.get('name')
    dept = request.form.get('department')
    contact = request.form.get('contact')
    l_type = request.form.get('leave_type')
    start = datetime.strptime(request.form.get('start_date'), '%Y-%m-%d').date()
    end = datetime.strptime(request.form.get('end_date'), '%Y-%m-%d').date()
    desc = request.form.get('description')
    
    new_leave = LeaveRequest(emp_id=emp_id, name=name, department=dept, contact=contact, leave_type=l_type, start_date=start, end_date=end, description=desc)
    db.session.add(new_leave)
    db.session.commit()
    flash('Leave request submitted successfully.', 'success')
    return redirect(url_for('leave.leave_management'))

@leave_bp.route('/update/<int:id>/<action>', methods=['POST'])
@login_required
@role_required('Admin', 'HR')
def update_leave(id, action):
    leave_req = LeaveRequest.query.get_or_404(id)
    
    is_hr_leave = leave_req.department == 'HR'

    # STRICT LEAVE APPROVAL LOGIC
    if current_user.role.name == 'Admin' and not is_hr_leave:
        flash('Admins can only approve HR leaves. HR must approve employee leaves.', 'danger')
        return redirect(url_for('leave.leave_management'))
        
    if current_user.role.name == 'HR' and is_hr_leave:
        flash('HR cannot approve HR leaves. Admin must approve HR leaves.', 'danger')
        return redirect(url_for('leave.leave_management'))

    if action == 'approve':
        leave_req.status = 'Approved'
    elif action == 'reject':
        leave_req.status = 'Rejected'
    
    db.session.commit()
    flash(f'Leave request {action}d.', 'success')
    return redirect(url_for('leave.leave_management'))