import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'nexus-enterprise-secure-key-2026'
    SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:@localhost/nexus_ems'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # EMAIL CONFIGURATION FOR RECRUITMENT
    # To use Gmail, you must generate an "App Password" in your Google Account Security settings.
    MAIL_USERNAME = 'your_real_email@gmail.com' 
    MAIL_PASSWORD = 'your_16_digit_app_password'