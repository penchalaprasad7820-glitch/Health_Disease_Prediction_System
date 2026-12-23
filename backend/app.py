import os
import json
import sys
from flask import Flask, render_template, redirect, url_for, request
from flask_login import current_user, login_required
from werkzeug.middleware.proxy_fix import ProxyFix

# Ensure project root is on sys.path
backend_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(backend_dir)
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from backend.database.db import init_db
from backend.services.auth_service import login_manager
from backend.routes.auth_routes import auth_bp, bcrypt
from backend.routes.prediction_routes import prediction_bp

template_dir = os.path.join(project_root, 'frontend', 'templates')
static_dir = os.path.join(project_root, 'frontend', 'static')

app = Flask(
    __name__,
    template_folder=template_dir,
    static_folder=static_dir
)
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)

# App Configuration
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'supersecretkey123')

# Initialize DB and Authentication
init_db()
bcrypt.init_app(app)
login_manager.init_app(app)

# Register API Blueprints
app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(prediction_bp, url_prefix='/api/predictions')

# Custom Jinja Filter
@app.template_filter('fromjson')
def fromjson_filter(value):
    try:
        return json.loads(value)
    except Exception:
        return {}

# Vercel Serverless ephemeral file serving (/tmp)
if os.environ.get('VERCEL'):
    from flask import send_from_directory
    @app.route('/static/shap/<path:filename>')
    def serve_tmp_shap(filename):
        return send_from_directory('/tmp/shap', filename)

    @app.route('/static/lime/<path:filename>')
    def serve_tmp_lime(filename):
        return send_from_directory('/tmp/lime', filename)

    @app.route('/static/reports/<path:filename>')
    def serve_tmp_reports(filename):
        return send_from_directory('/tmp/reports', filename)

# ----------------- UI ROUTES -----------------
@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return render_template('landing.html', title='Welcome to MediPredict AI')

@app.route('/login')
def login_page():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return render_template('login.html', title='Login')

@app.route('/register')
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return render_template('register.html', title='Register')

@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html', title='Dashboard')

@app.route('/predict')
@login_required
def predict_page():
    return render_template('predict.html', title='New Prediction')

@app.route('/results')
@login_required
def results_page():
    return render_template('results.html', title='Results')

@app.route('/forgot-password')
def forgot_password_page():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return render_template('forgot_password.html', title='Forgot Password')

@app.route('/reset-password')
def reset_password_page():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return render_template('reset_password.html', title='Reset Password')

if __name__ == '__main__':
    app.run(debug=True, port=5000)
