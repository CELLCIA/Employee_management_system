from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from utils.permissions import role_required
from models.employee import db, Employee

emp_bp = Blueprint('emp', __name__, url_prefix='/employees')

@emp_bp.route('/', methods=['GET'])
@login_required
@role_required('Admin', 'HR')
def list_employees():
    dept_filter = request.args.get('department')
    search_query = request.args.get('search')
    query = Employee.query
    
    if dept_filter and dept_filter != 'All Departments':
        query = query.filter(Employee.department == dept_filter)
    if search_query:
        query = query.filter((Employee.name.ilike(f'%{search_query}%')) | (Employee.emp_id.ilike(f'%{search_query}%')))
        
    employees = query.order_by(Employee.created_at.desc()).all()
    departments = [r[0] for r in db.session.query(Employee.department).distinct().all()]
    return render_template('employees.html', employees=employees, departments=departments, current_dept=dept_filter, search_query=search_query)

# ONLY ADMIN CAN ADD
@emp_bp.route('/add', methods=['POST'])
@login_required
@role_required('Admin')
def add_employee():
    name = request.form.get('name')
    emp_id = request.form.get('emp_id')
    role_title = request.form.get('role_title')
    department = request.form.get('department')
    
    if Employee.query.filter_by(emp_id=emp_id).first():
        flash('Employee ID already exists.', 'danger')
        return redirect(url_for('emp.list_employees'))
        
    new_emp = Employee(name=name, emp_id=emp_id, role_title=role_title, department=department)
    db.session.add(new_emp)
    db.session.commit()
    flash(f'Created {name} with ID: {emp_id}. They can now register.', 'success')
    return redirect(url_for('emp.list_employees'))

@emp_bp.route('/delete/<int:id>', methods=['POST'])
@login_required
@role_required('Admin')
def delete_employee(id):
    emp = Employee.query.get_or_404(id)
    db.session.delete(emp)
    db.session.commit()
    flash('Employee deleted successfully.', 'success')
    return redirect(url_for('emp.list_employees'))