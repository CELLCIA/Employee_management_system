from flask import Flask
from config import Config
from models.user import db, login_manager
from routes.auth_routes import auth_bp
from routes.dashboard_routes import dash_bp
from routes.employee_routes import emp_bp
from routes.leave_routes import leave_bp
from routes.payroll_routes import payroll_bp
from routes.recruitment_routes import recruit_bp
from routes.announcement_routes import announce_bp
from flask_login import current_user

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message_category = 'warning'

    app.register_blueprint(auth_bp)
    app.register_blueprint(dash_bp)
    app.register_blueprint(emp_bp)
    app.register_blueprint(leave_bp)
    app.register_blueprint(payroll_bp)
    app.register_blueprint(recruit_bp)
    app.register_blueprint(announce_bp)

    with app.app_context():
        db.create_all()
        seed_system_data() # <--- THIS WAS MISSING! It now successfully saves to the database.

    @app.context_processor
    def inject_notifications():
        unread = 0
        if current_user.is_authenticated:
            from models.announcement import Announcement
            unread_direct = Announcement.query.filter_by(target_type='Employee', target_value=current_user.auth_code_used, is_read=False).count()
            unread_replies = Announcement.query.filter_by(sender_name=current_user.username, sender_is_read=False).count()
            
            unread_admin = 0
            if current_user.role.name == 'Admin':
                unread_admin = Announcement.query.filter_by(target_type='Admin', is_read=False).count()
                
            unread = unread_direct + unread_replies + unread_admin
        return dict(pending_notifs=unread)

    return app

def seed_system_data():
    from models.role import Role
    from models.user import User
    from models.employee import Employee

    # 1. Ensure Roles exist
    if not Role.query.first():
        db.session.add_all([Role(name='Admin'), Role(name='HR'), Role(name='Employee')])
        db.session.commit()

    # 2. Seed Requested Users
    if not User.query.filter_by(username='admin').first():
        admin_role = Role.query.filter_by(name='Admin').first()
        hr_role = Role.query.filter_by(name='HR').first()
        emp_role = Role.query.filter_by(name='Employee').first()

        # Seed Employees
        admin_emp = Employee(name='System Admin', emp_id='ADM001', role_title='Master Admin', department='Management', is_registered=True, base_salary=100000)
        hr_emp = Employee(name='Cell HR', emp_id='HR-CELL', role_title='HR Director', department='HR', is_registered=True, base_salary=80000)
        emp_leo = Employee(name='Leo', emp_id='EMP-LEO', role_title='Software Engineer', department='Engineering', is_registered=True, base_salary=60000)
        
        db.session.add_all([admin_emp, hr_emp, emp_leo])
        db.session.commit()

        # Seed Users
        admin_user = User(username='admin', email='admin@ems.com', role_id=admin_role.id, auth_code_used='ADM001')
        admin_user.set_password('@admin2026#')

        hr_user = User(username='cell', email='cell@ems.com', role_id=hr_role.id, auth_code_used='HR-CELL')
        hr_user.set_password('@sheisveryhot00')

        emp_user = User(username='leo', email='leo@ems.com', role_id=emp_role.id, auth_code_used='EMP-LEO')
        emp_user.set_password('@cr7isthebest')

        db.session.add_all([admin_user, hr_user, emp_user])
        db.session.commit()

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, port=5000)