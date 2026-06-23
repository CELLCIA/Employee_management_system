from models.user import db
from datetime import datetime

class Announcement(db.Model):
    __tablename__ = 'announcements'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    message = db.Column(db.Text, nullable=False)
    target_type = db.Column(db.String(50), nullable=False) # All, Department, Employee
    target_value = db.Column(db.String(100))
    sender_name = db.Column(db.String(100), nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    sender_is_read = db.Column(db.Boolean, default=True) # Tracks if sender read the replies
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    replies = db.relationship('AnnouncementReply', backref='announcement', lazy=True)

class AnnouncementReply(db.Model):
    __tablename__ = 'announcement_replies'
    id = db.Column(db.Integer, primary_key=True)
    announcement_id = db.Column(db.Integer, db.ForeignKey('announcements.id'), nullable=False)
    sender_name = db.Column(db.String(100), nullable=False)
    message = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)