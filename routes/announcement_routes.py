from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models.announcement import db, Announcement, AnnouncementReply
from models.employee import Employee

announce_bp = Blueprint('announce', __name__, url_prefix='/announcements')

@announce_bp.route('/', methods=['GET'])
@login_required
def notifications():
    my_emp = Employee.query.filter_by(emp_id=current_user.auth_code_used).first()
    my_dept = my_emp.department if my_emp else ''
    my_id = current_user.auth_code_used

    # 1. Mark direct notifications to me as read
    unread_direct = Announcement.query.filter_by(target_type='Employee', target_value=my_id, is_read=False).all()
    for u in unread_direct: u.is_read = True
        
    # 2. Mark replies to my announcements as read
    my_announcements = Announcement.query.filter_by(sender_name=current_user.username, sender_is_read=False).all()
    for a in my_announcements: a.sender_is_read = True
        
    db.session.commit()

    announcements = Announcement.query.filter(
        (Announcement.target_type == 'All') |
        ((Announcement.target_type == 'Department') & (Announcement.target_value == my_dept)) |
        ((Announcement.target_type == 'Employee') & (Announcement.target_value == my_id)) |
        (Announcement.sender_name == current_user.username)
    ).order_by(Announcement.created_at.desc()).all()

    departments = [r[0] for r in db.session.query(Employee.department).distinct().all()] if current_user.role.name in ['Admin', 'HR'] else []
    return render_template('announcements.html', announcements=announcements, departments=departments)

@announce_bp.route('/post', methods=['POST'])
@login_required
def post_announcement():
    if current_user.role.name not in ['Admin', 'HR']: return redirect(url_for('announce.notifications'))
    target_type = request.form.get('target_type')
    target_value = request.form.get('target_dept') if target_type == 'Department' else request.form.get('target_emp') if target_type == 'Employee' else 'All'

    new_ann = Announcement(title=request.form.get('title'), message=request.form.get('message'), target_type=target_type, target_value=target_value, sender_name=current_user.username)
    db.session.add(new_ann)
    db.session.commit()
    flash('Announcement sent successfully.', 'success')
    return redirect(url_for('announce.notifications'))

@announce_bp.route('/reply/<int:id>', methods=['POST'])
@login_required
def reply(id):
    new_reply = AnnouncementReply(announcement_id=id, sender_name=current_user.username, message=request.form.get('message'))
    
    # Notify the original sender that a new reply has arrived
    announcement = Announcement.query.get(id)
    announcement.sender_is_read = False
    
    db.session.add(new_reply)
    db.session.commit()
    flash('Reply posted.', 'success')
    return redirect(url_for('announce.notifications'))