from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import login_required, current_user
from utils.permissions import role_required
from models.recruitment import db, JobPosting, Applicant
from models.employee import Employee
from models.announcement import Announcement
import smtplib
from email.mime.text import MIMEText

recruit_bp = Blueprint('recruit', __name__, url_prefix='/recruitment')

def send_real_email(to_email, name, job, date, time, msg_desc):
    try:
        body = f"Dear {name},\n\nYou have been selected for an interview for the position of {job}.\n\nDate: {date}\nTime: {time}\n\nMessage from Admin:\n{msg_desc}\n\nBest Regards,\nNexus Enterprise HR"
        msg = MIMEText(body)
        msg['Subject'] = f"Interview Scheduled: {job}"
        msg['From'] = current_app.config['MAIL_USERNAME']
        msg['To'] = to_email
        
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(current_app.config['MAIL_USERNAME'], current_app.config['MAIL_PASSWORD'])
        server.send_message(msg)
        server.quit()
        return True
    except Exception as e:
        print(f"Email Failed to Send: {e}")
        return False

@recruit_bp.route('/', methods=['GET'])
@login_required
@role_required('Admin', 'HR')
def recruitment_dashboard():
    if current_user.role.name == 'Admin':
        jobs = JobPosting.query.filter(JobPosting.seats > 0).order_by(JobPosting.created_at.desc()).all()
        hrs = Employee.query.filter_by(department='HR').all()
        return render_template('recruitment.html', jobs=jobs, hrs=hrs)
    else:
        my_id = current_user.auth_code_used
        pending_interviews = Applicant.query.filter_by(interviewer_id=my_id, status='Interview Scheduled').order_by(Applicant.created_at.desc()).all()
        history = Applicant.query.filter(Applicant.interviewer_id == my_id, Applicant.status == 'Completed').order_by(Applicant.created_at.desc()).all()
        return render_template('recruitment.html', pending_interviews=pending_interviews, history=history)

@recruit_bp.route('/post_job', methods=['POST'])
@login_required
@role_required('Admin')
def post_job():
    new_job = JobPosting(
        title=request.form.get('title'), 
        area=request.form.get('area'), 
        salary=request.form.get('salary'), 
        seats=int(request.form.get('seats', 1)),
        description=request.form.get('description')
    )
    db.session.add(new_job)
    db.session.commit()
    flash('New job posted successfully.', 'success')
    return redirect(url_for('recruit.recruitment_dashboard'))

@recruit_bp.route('/schedule_direct/<int:job_id>', methods=['POST'])
@login_required
@role_required('Admin')
def schedule_direct(job_id):
    job = JobPosting.query.get_or_404(job_id)
    c_name = request.form.get('name')
    c_email = request.form.get('email')
    c_desc = request.form.get('description')
    date = request.form.get('date')
    time = request.form.get('time')
    hr_emp_id = request.form.get('hr_emp_id')
    
    new_app = Applicant(job_id=job.id, name=c_name, email=c_email, status='Interview Scheduled', interview_date=date, interview_time=time, interviewer_id=hr_emp_id)
    db.session.add(new_app)
    
    hr_name = Employee.query.filter_by(emp_id=hr_emp_id).first().name
    
    notif = Announcement(
        title=f"Interview Assigned: {c_name}",
        message=f"Admin scheduled an interview for {c_name} ({job.title}) on {date} at {time}. Please conduct this interview.",
        target_type='Employee',
        target_value=hr_emp_id,
        sender_name='System Admin'
    )
    db.session.add(notif)
    db.session.commit()
    
    # Send actual email
    email_sent = send_real_email(c_email, c_name, job.title, date, time, c_desc)
    
    if email_sent:
        flash(f'Interview scheduled, notification sent to {hr_name}, and Email successfully sent to {c_email}.', 'success')
    else:
        flash(f'Interview scheduled, but Email failed (Check your config.py credentials).', 'warning')
        
    return redirect(url_for('recruit.recruitment_dashboard'))

@recruit_bp.route('/complete_interview/<int:id>', methods=['POST'])
@login_required
@role_required('HR')
def complete_interview(id):
    applicant = Applicant.query.get_or_404(id)
    selected_count = int(request.form.get('selected_count', 1))
    
    applicant.status = 'Completed'
    
    if applicant.job.seats > 0:
        applicant.job.seats -= selected_count
        if applicant.job.seats < 0: applicant.job.seats = 0
        
    db.session.commit()
    flash(f'Interview Completed. {selected_count} seat(s) successfully deducted.', 'success')
    return redirect(url_for('recruit.recruitment_dashboard'))