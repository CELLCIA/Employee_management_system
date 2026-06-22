import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'nexus-enterprise-secure-key-2026'
    # Default XAMPP MySQL configuration (no password for root usually)
    SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:@localhost/nexus_ems'
    SQLALCHEMY_TRACK_MODIFICATIONS = False