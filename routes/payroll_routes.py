from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from utils.permissions import role_required
from models.employee import db, Employee
from models.payroll import PayrollRecord
from datetime import datetime

payroll_bp = Blueprint('payroll', __name__, url_prefix='/payroll')

@payroll_bp.route('/', methods=['GET', 'POST'])
@login_required
def manage_payroll():
    now = datetime.now()
    selected_month = request.args.get('month', now.strftime('%B'))
    selected_year = int(request.args.get('year', now.year))
    filter_dept = request.args.get('filter_dept', 'ALL')

    if current_user.role.name == 'Admin':
        employees = Employee.query.all()
        for emp in employees:
            exists = PayrollRecord.query.filter_by(emp_id=emp.id, month=selected_month, year=selected_year).first()
            if not exists:
                new_record = PayrollRecord(emp_id=emp.id, month=selected_month, year=selected_year, amount=emp.base_salary)
                db.session.add(new_record)
        db.session.commit()

        # APPLY DEPARTMENT FILTER TO TABLE VIEW
        query = PayrollRecord.query.filter_by(month=selected_month, year=selected_year)
        if filter_dept != 'ALL':
            query = query.join(Employee).filter(Employee.department == filter_dept)
            
        records = query.all()
        approved_count = sum(1 for r in records if r.status == 'Approved')
        pending_count = sum(1 for r in records if r.status == 'Pending')
        departments = [r[0] for r in db.session.query(Employee.department).distinct().all()]

        return render_template('payroll.html', records=records, approved_count=approved_count, pending_count=pending_count, departments=departments, selected_month=selected_month, selected_year=selected_year, filter_dept=filter_dept)
    else:
        my_emp = Employee.query.filter_by(emp_id=current_user.auth_code_used).first()
        my_records = PayrollRecord.query.filter_by(emp_id=my_emp.id).order_by(PayrollRecord.year.desc(), PayrollRecord.id.desc()).all()
        return render_template('payroll.html', my_records=my_records, my_data=my_emp)

@payroll_bp.route('/approve', methods=['POST'])
@login_required
@role_required('Admin')
def approve_payment():
    dept = request.form.get('department')
    month = request.form.get('month')
    year = request.form.get('year')

    if dept != 'ALL':
        records = PayrollRecord.query.join(Employee).filter(Employee.department == dept, PayrollRecord.month == month, PayrollRecord.year == year).all()
        for r in records: r.status = 'Approved'
    else:
        records = PayrollRecord.query.filter_by(month=month, year=year).all()
        for r in records: r.status = 'Approved'
            
    db.session.commit()
    flash(f'Payments approved for {dept} ({month} {year}).', 'success')
    return redirect(url_for('payroll.manage_payroll', month=month, year=year, filter_dept=dept))

@payroll_bp.route('/approve_single/<int:id>', methods=['POST'])
@login_required
@role_required('Admin')
def approve_single(id):
    rec = PayrollRecord.query.get_or_404(id)
    rec.status = 'Approved'
    db.session.commit()
    flash(f'Payment approved for {rec.employee.name}.', 'success')
    return redirect(url_for('payroll.manage_payroll', month=rec.month, year=rec.year))

@payroll_bp.route('/edit_salary/<int:id>', methods=['POST'])
@login_required
@role_required('Admin')
def edit_salary(id):
    emp = Employee.query.get_or_404(id)
    emp.base_salary = request.form.get('salary')
    PayrollRecord.query.filter_by(emp_id=emp.id, status='Pending').update({PayrollRecord.amount: emp.base_salary})
    db.session.commit()
    flash('Base Salary updated successfully.', 'success')
    return redirect(url_for('payroll.manage_payroll'))