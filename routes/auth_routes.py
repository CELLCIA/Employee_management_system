from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_user, logout_user, current_user
from models.user import db, User
from models.role import Role
from utils.validators import validate_password

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dash.dashboard'))
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            login_user(user, remember=True)
            return redirect(url_for('dash.dashboard'))
        else:
            flash('Invalid username or password', 'danger')
    return render_template('login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dash.dashboard'))
    roles = Role.query.all()
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        role_id = request.form.get('role_id')
        auth_id_input = request.form.get('auth_id') 

        if password != confirm_password:
            flash('Passwords do not match.', 'danger')
            return redirect(url_for('auth.register'))
        if not validate_password(password):
            flash('Password must be 8+ chars, 1 number, 1 special char.', 'danger')
            return redirect(url_for('auth.register'))
        if User.query.filter_by(username=username).first() or User.query.filter_by(email=email).first():
            flash('Username or Email already exists.', 'danger')
            return redirect(url_for('auth.register'))

        role = Role.query.get(role_id)
        if role.name == 'Admin':
            flash('Only one Admin is permitted. System is already seeded.', 'danger')
            return redirect(url_for('auth.register'))
        else:
            from models.employee import Employee
            emp_record = Employee.query.filter_by(emp_id=auth_id_input).first()
            if not emp_record:
                flash('Employee ID not found. Admin must add you to the system first.', 'danger')
                return redirect(url_for('auth.register'))
            if emp_record.is_registered:
                flash('This Employee ID has already been registered.', 'danger')
                return redirect(url_for('auth.register'))
            emp_record.is_registered = True

        new_user = User(username=username, email=email, role_id=role_id, auth_code_used=auth_id_input)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('auth.login'))
    return render_template('register.html', roles=roles)

@auth_bp.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('auth.login'))