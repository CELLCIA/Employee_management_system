from models.user import db
from datetime import datetime

class Employee(db.Model):
    __tablename__ = 'employees'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    emp_id = db.Column(db.String(50), unique=True, nullable=False)
    role_title = db.Column(db.String(100), nullable=False)
    department = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_registered = db.Column(db.Boolean, default=False)
    base_salary = db.Column(db.Integer, default=50000)
    
    payroll_history = db.relationship('PayrollRecord', backref='employee', lazy=True)