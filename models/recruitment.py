from models.user import db
from datetime import datetime

class JobPosting(db.Model):
    __tablename__ = 'job_postings'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    area = db.Column(db.String(100), nullable=False)
    salary = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    seats = db.Column(db.Integer, default=1)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    applicants = db.relationship('Applicant', backref='job', lazy=True)

class Applicant(db.Model):
    __tablename__ = 'applicants'
    id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, db.ForeignKey('job_postings.id'), nullable=False)
    name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), nullable=False)
    status = db.Column(db.String(50), default='Applied') 
    interview_date = db.Column(db.String(50))
    interview_time = db.Column(db.String(50))
    interviewer_id = db.Column(db.String(50))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)