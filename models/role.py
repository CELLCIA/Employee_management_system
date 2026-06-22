from models.user import db

class Role(db.Model):
    __tablename__ = 'roles'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    users = db.relationship('User', backref='role', lazy=True)
    auth_ids = db.relationship('AuthorizedId', backref='role', lazy=True)

class AuthorizedId(db.Model):
    __tablename__ = 'authorized_ids'
    id = db.Column(db.Integer, primary_key=True)
    auth_code = db.Column(db.String(50), unique=True, nullable=False)
    role_id = db.Column(db.Integer, db.ForeignKey('roles.id'), nullable=False)
    is_used = db.Column(db.Boolean, default=False)