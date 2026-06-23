from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from utils.permissions import role_required
from models.recruitment import db, JobPosting, Applicant
from models.employee import Employee
from models.announcement import Announcement

recruit_bp = Blueprint('recruit', __name__, url_prefix='/recruitment')

@recruit_bp.route('/', methods=['GET'])
@login_required
@role_required('Admin', 'HR')
def recruitment_dashboard():
    jobs = JobPosting.query.order_by(JobPosting.created_at.desc()).all()
    applicants = Applicant.query.order_by(Applicant.created_at.desc()).all()
    hrs = Employee.query.filter_by(department='HR').all() # Feed HR list to modal
    return render_template('recruitment.html', jobs=jobs, applicants=applicants, hrs=hrs)

@recruit_bp.route('/post_job', methods=['POST'])
@login_required
@role_required('Admin')
def post_job():
    new_job = JobPosting(title=request.form.get('title'), area=request.form.get('area'), salary=request.form.get('salary'), description=request.form.get('description'))
    db.session.add(new_job)
    db.session.commit()
    flash('New job posted successfully.', 'success')
    return redirect(url_for('recruit.recruitment_dashboard'))

@recruit_bp.route('/schedule_interview/<int:id>', methods=['POST'])
@login_required
@role_required('Admin')
def schedule_interview(id):
    applicant = Applicant.query.get_or_404(id)
    hr_emp_id = request.form.get('hr_emp_id')
    
    applicant.status = 'Interview Scheduled'
    
    # Notify specific HR
    notif = Announcement(
        title=f"Interview Assigned: {applicant.name}",
        message=f"Admin has scheduled an interview for {applicant.name} ({applicant.job.title}). Please review their application and conduct the interview.",
        target_type='Employee',
        target_value=hr_emp_id,
        sender_name='System Admin'
    )
    db.session.add(notif)
    db.session.commit()
    flash(f'Interview scheduled and notification sent to HR.', 'success')
    return redirect(url_for('recruit.recruitment_dashboard'))

@recruit_bp.route('/update_applicant/<int:id>/<status>', methods=['POST'])
@login_required
@role_required('Admin', 'HR')
def update_applicant(id, status):
    applicant = Applicant.query.get_or_404(id)
    if status == 'Selected by HR' and current_user.role.name == 'HR':
        applicant.status = 'Selected by HR'
    elif status == 'Offered' and current_user.role.name == 'Admin':
        applicant.status = 'Offered'
    db.session.commit()
    flash(f'Applicant status updated to {status}.', 'success')
    return redirect(url_for('recruit.recruitment_dashboard'))

@recruit_bp.route('/apply/<int:job_id>', methods=['POST'])
def apply(job_id):
    new_app = Applicant(job_id=job_id, name=request.form.get('name'), email=request.form.get('email'))
    db.session.add(new_app)
    db.session.commit()
    flash('Simulated Application received.', 'success')
    return redirect(url_for('recruit.recruitment_dashboard'))