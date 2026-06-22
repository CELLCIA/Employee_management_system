from flask import Flask
from config import Config
from models.user import db, login_manager
from routes.auth_routes import auth_bp
from routes.dashboard_routes import dash_bp
from routes.employee_routes import emp_bp
from routes.leave_routes import leave_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message_category = 'warning'

    # Register Blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(dash_bp)
    app.register_blueprint(emp_bp)
    app.register_blueprint(leave_bp)

    with app.app_context():
        db.create_all()

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, port=5000)