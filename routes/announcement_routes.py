from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models.announcement import db, Announcement, AnnouncementReply
from models.employee import Employee

announce_bp = Blueprint('announce', __name__, url_prefix='/announcements')

@announce_bp.route('/', methods=['GET'])
@login_required
def notifications():
    view = request.args.get('view', 'inbox')
    my_emp = Employee.query.filter_by(emp_id=current_user.auth_code_used).first()
    my_dept = my_emp.department if my_emp else ''
    my_id = current_user.auth_code_used

    unread_ids = []

    # 1. Collect and Mark direct notifications to me as read
    unread_direct = Announcement.query.filter_by(target_type='Employee', target_value=my_id, is_read=False).all()
    for u in unread_direct: 
        unread_ids.append(u.id)
        u.is_read = True
        
    # 2. Collect and Mark replies to my announcements as read
    my_announcements = Announcement.query.filter_by(sender_name=current_user.username, sender_is_read=False).all()
    for a in my_announcements: 
        unread_ids.append(a.id)
        a.sender_is_read = True

    # 3. Collect and Mark Admin notifications as read if I am Admin
    if current_user.role.name == 'Admin':
        unread_admin = Announcement.query.filter_by(target_type='Admin', is_read=False).all()
        for u in unread_admin: 
            unread_ids.append(u.id)
            u.is_read = True
        
    db.session.commit()

    if view == 'sent':
        # ONLY show messages sent by the current user
        announcements = Announcement.query.filter_by(sender_name=current_user.username).order_by(Announcement.created_at.desc()).all()
    else:
        # ONLY show incoming notifications (Hide own sent messages)
        announcements = Announcement.query.filter(
            (Announcement.target_type == 'All') |
            ((Announcement.target_type == 'Department') & (Announcement.target_value == my_dept)) |
            ((Announcement.target_type == 'Employee') & (Announcement.target_value == my_id)) |
            ((Announcement.target_type == 'Admin') & (current_user.role.name == 'Admin'))
        ).filter(Announcement.sender_name != current_user.username).order_by(Announcement.created_at.desc()).all()

    departments = [r[0] for r in db.session.query(Employee.department).distinct().all()] if current_user.role.name in ['Admin', 'HR'] else []
    
    return render_template('announcements.html', announcements=announcements, departments=departments, unread_ids=unread_ids, view=view)

@announce_bp.route('/post', methods=['POST'])
@login_required
def post_announcement():
    target_type = request.form.get('target_type')
    
    if target_type == 'Department': target_value = request.form.get('target_dept')
    elif target_type == 'Employee': target_value = request.form.get('target_emp')
    elif target_type == 'Admin': target_value = 'Admin'
    else: target_value = 'All'

    new_ann = Announcement(title=request.form.get('title'), message=request.form.get('message'), target_type=target_type, target_value=target_value, sender_name=current_user.username)
    db.session.add(new_ann)
    db.session.commit()
    flash('Announcement sent successfully.', 'success')
    return redirect(url_for('announce.notifications', view='sent'))

@announce_bp.route('/reply/<int:id>', methods=['POST'])
@login_required
def reply(id):
    announcement = Announcement.query.get_or_404(id)
    reply_msg = request.form.get('message')

    new_reply = AnnouncementReply(announcement_id=id, sender_name=current_user.username, message=reply_msg)
    db.session.add(new_reply)
    
    announcement.sender_is_read = False

    from models.user import User
    original_user = User.query.filter_by(username=announcement.sender_name).first()
    
    if original_user:
        direct_alert = Announcement(
            title=f"Reply from {current_user.username}",
            message=f"Regarding '{announcement.title}':\n{reply_msg}",
            target_type='Employee',
            target_value=original_user.auth_code_used,
            sender_name=current_user.username
        )
        db.session.add(direct_alert)

    db.session.commit()
    flash('Reply posted and user notified.', 'success')
    return redirect(request.referrer)