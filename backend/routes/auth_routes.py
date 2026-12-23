import datetime
import os
import re
import secrets
import smtplib
import ssl
from urllib.parse import urlencode

from flask import Blueprint, request, jsonify, redirect, current_app
from flask_bcrypt import Bcrypt
from flask_login import login_user, logout_user, login_required, current_user
import mongoengine

from backend.models.user import User
from backend.database.db import dump_mock_db
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

auth_bp = Blueprint('auth', __name__)
bcrypt = Bcrypt()

EMAIL_REGEX = re.compile(r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$')
PHONE_REGEX = re.compile(r'^\+?[\d\s\-()]{7,20}$')

def is_valid_email(email_str):
    if not email_str or not isinstance(email_str, str):
        return False
    email_str = email_str.strip()
    if len(email_str) > 254:
        return False
    return bool(EMAIL_REGEX.match(email_str))

def extract_phone_number(value):
    """Return a normalized phone number string only if value looks like a phone number."""
    if not value or not isinstance(value, str):
        return ''
    raw = value.strip()
    if not PHONE_REGEX.match(raw):
        return ''
    digits = ''.join(c for c in raw if c.isdigit())
    if not 7 <= len(digits) <= 15:
        return ''
    return f"+{digits}" if raw.startswith('+') else digits

def _find_user_by_phone(clean_phone):
    """Look up a user by normalized phone, matching with or without a leading '+'."""
    candidates = [clean_phone]
    if clean_phone.startswith('+'):
        candidates.append(clean_phone[1:])
    else:
        candidates.append(f"+{clean_phone}")
    for candidate in candidates:
        user = User.objects(phone=candidate).first()
        if user:
            return user
    return None

def _find_user_by_identifier(identifier):
    """Resolve a user by email, phone number, or username."""
    clean_phone = ''
    if '@' in identifier:
        return User.objects(email=identifier.lower()).first(), clean_phone
    clean_phone = extract_phone_number(identifier)
    if clean_phone:
        user = _find_user_by_phone(clean_phone)
        if user:
            return user, clean_phone
    return User.objects(username=identifier).first(), clean_phone

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400
        
    username = (data.get('username') or '').strip()
    email = (data.get('email') or '').strip().lower()
    phone_raw = (data.get('phone') or '').strip()
    password = data.get('password')
    role = data.get('role', 'User')
    
    if not username or not email or not password:
        return jsonify({"error": "Username, email, and password are required"}), 400
        
    if not is_valid_email(email):
        return jsonify({"error": "Please enter a valid email address (e.g., name@example.com)"}), 400

    phone = None
    if phone_raw:
        phone = extract_phone_number(phone_raw)
        if not phone:
            return jsonify({"error": "Please enter a valid mobile phone number (7-15 digits)"}), 400
        
    try:
        if User.objects(email=email).first():
            return jsonify({"error": "An account with that email already exists"}), 400
            
        if User.objects(username=username).first():
            return jsonify({"error": "An account with that username already exists"}), 400
            
        hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
        user = User(username=username, email=email, password=hashed_password, role=role, phone=phone)
        user.save()
        dump_mock_db()
        
        return jsonify({"message": "User registered successfully"}), 201
    except mongoengine.errors.ValidationError:
        return jsonify({"error": "Invalid email address format"}), 400
    except Exception as e:
        return jsonify({"error": f"Registration failed: {str(e)}"}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400
        
    email = (data.get('email') or '').strip().lower()
    password = data.get('password')
    
    if not email or not password:
        return jsonify({"error": "Email and password are required"}), 400
        
    if not is_valid_email(email):
        return jsonify({"error": "Please enter a valid email address format"}), 400
        
    try:
        user = User.objects(email=email).first()
        
        if not user:
            return jsonify({"error": "No account found with that email address"}), 404
            
        if not bcrypt.check_password_hash(user.password, password):
            return jsonify({"error": "Incorrect password. Please try again."}), 401
            
        login_user(user, remember=data.get('remember', False))
        return jsonify({
            "message": "Logged in successfully",
            "user": {
                "id": str(user.id),
                "username": user.username,
                "email": user.email,
                "role": user.role
            }
        }), 200
    except Exception as e:
        return jsonify({"error": "Database connection failed. Please check your MongoDB configuration."}), 500

@auth_bp.route('/logout', methods=['GET', 'POST'])
def logout():
    logout_user()
    return redirect('/')

@auth_bp.route('/user', methods=['GET'])
@login_required
def get_user():
    return jsonify({
        "id": str(current_user.id),
        "username": current_user.username,
        "email": current_user.email,
        "role": current_user.role
    }), 200

def generate_otp():
    return str(secrets.randbelow(900000) + 100000)

def send_real_sms(to_phone, otp):
    """Send OTP via SMS using Twilio, Fast2SMS, or generic SMS gateway."""
    # Twilio SMS
    twilio_sid = os.environ.get('TWILIO_ACCOUNT_SID')
    twilio_token = os.environ.get('TWILIO_AUTH_TOKEN')
    twilio_from = os.environ.get('TWILIO_PHONE_NUMBER')
    
    if twilio_sid and twilio_token and twilio_from:
        import urllib.request
        import urllib.parse
        import base64
        url = f"https://api.twilio.com/2010-04-01/Accounts/{twilio_sid}/Messages.json"
        data = urllib.parse.urlencode({
            'To': to_phone,
            'From': twilio_from,
            'Body': f"Your Disease Prediction System password recovery OTP is: {otp}. Valid for 15 minutes."
        }).encode('utf-8')
        
        req = urllib.request.Request(url, data=data)
        auth = base64.b64encode(f"{twilio_sid}:{twilio_token}".encode('utf-8')).decode('utf-8')
        req.add_header("Authorization", f"Basic {auth}")
        
        with urllib.request.urlopen(req, timeout=10) as resp:
            if resp.status not in (200, 201):
                raise RuntimeError(f"Twilio returned status {resp.status}")
        return True

    # Fast2SMS (Indian SMS gateway)
    fast2sms_key = os.environ.get('FAST2SMS_API_KEY')
    if fast2sms_key:
        import urllib.request
        import json
        clean_number = ''.join(c for c in to_phone if c.isdigit())[-10:]
        url = "https://www.fast2sms.com/dev/bulkV2"
        payload = json.dumps({
            "route": "otp",
            "variables_values": otp,
            "numbers": clean_number
        }).encode('utf-8')
        req = urllib.request.Request(url, data=payload, headers={
            'authorization': fast2sms_key,
            'Content-Type': 'application/json'
        })
        with urllib.request.urlopen(req, timeout=10) as resp:
            res_data = json.loads(resp.read().decode('utf-8'))
            if not res_data.get('return'):
                raise RuntimeError(res_data.get('message', 'Fast2SMS delivery failed'))
        return True

    raise RuntimeError(
        "SMS delivery is not configured. Add TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, "
        "and TWILIO_PHONE_NUMBER to your .env file, or send the OTP to your email."
    )

def send_real_email(to_email, otp, base_url='http://localhost:5000'):
    sender_email = (os.environ.get('MAIL_USERNAME') or '').strip().strip('"').strip("'")
    sender_password = (os.environ.get('MAIL_PASSWORD') or '').strip().strip('"').strip("'")
    
    if not sender_email or not sender_password:
        raise RuntimeError(
            "Email delivery is not configured. Add MAIL_USERNAME and MAIL_PASSWORD "
            "to your .env file, then restart the app."
        )

    smtp_server = os.environ.get('MAIL_SERVER', 'smtp.gmail.com').strip()
    if smtp_server.lower() == 'smtp.gmail.com':
        if not sender_email.lower().endswith('@gmail.com'):
            raise RuntimeError("For Gmail SMTP, MAIL_USERNAME must be your full @gmail.com address.")
        clean_pwd = ''.join(sender_password.split())
        if len(clean_pwd) != 16:
            raise RuntimeError(
                "Your Gmail MAIL_PASSWORD must be a 16-character Google App Password. "
                "Go to myaccount.google.com -> Security -> 2-Step Verification -> App Passwords, "
                "generate a 16-character password, paste it into .env as MAIL_PASSWORD, and restart the app."
            )
        sender_password = clean_pwd

    try:
        smtp_port = int(os.environ.get('MAIL_PORT', '587'))
    except ValueError as exc:
        raise RuntimeError("MAIL_PORT must be a valid port number") from exc
    if not 1 <= smtp_port <= 65535:
        raise RuntimeError("MAIL_PORT must be between 1 and 65535")

    reset_link = f"{base_url}/reset-password?{urlencode({'email': to_email, 'otp': otp})}"
        
    msg = MIMEMultipart('alternative')
    msg['From'] = f"Disease Prediction System <{sender_email}>"
    msg['To'] = to_email
    msg['Subject'] = f"Your Password Recovery OTP: {otp} - Disease Prediction System"
        
    text_body = f"""Hello,

You requested a password reset for your Disease Prediction System account.

Your 6-digit OTP code to enter on the website is:
OTP: {otp}

Or click the direct recovery link below:
{reset_link}

This link and code will expire in 15 minutes.
If you did not request this, please ignore this email.
"""
    html_body = f"""
        <div style="font-family: Arial, sans-serif; max-width: 600px; margin: auto; padding: 25px; border: 1px solid #e2e8f0; border-radius: 12px; background: #ffffff;">
            <div style="text-align: center; margin-bottom: 20px;">
                <h2 style="color: #0d6efd; margin: 0;">Disease Prediction System</h2>
                <p style="color: #64748b; font-size: 14px;">Secure Account Password Recovery</p>
            </div>
            <p style="color: #334155; font-size: 16px;">Hello,</p>
            <p style="color: #334155; font-size: 15px; line-height: 1.5;">
                We received a request to recover the password for your account. Please enter this 6-digit verification code on the website:
            </p>
            <div style="background: #f8fafc; padding: 18px; border-radius: 8px; text-align: center; margin: 25px 0;">
                <p style="margin: 0; color: #64748b; font-size: 13px;">Your 6-digit verification OTP:</p>
                <p style="margin: 8px 0 0; font-size: 32px; font-weight: bold; letter-spacing: 6px; color: #0d6efd;">{otp}</p>
            </div>
            <div style="text-align: center; margin: 20px 0;">
                <a href="{reset_link}" style="background-color: #0d6efd; color: #ffffff; padding: 12px 24px; text-decoration: none; font-size: 15px; font-weight: bold; border-radius: 6px; display: inline-block;">Or Reset Directly Online</a>
            </div>
            <p style="color: #94a3b8; font-size: 12px; line-height: 1.4;">
                This OTP is valid for <strong>15 minutes</strong>. If you did not request this password reset, no action is required and you can safely ignore this email.
            </p>
        </div>
    """
    msg.attach(MIMEText(text_body, 'plain'))
    msg.attach(MIMEText(html_body, 'html'))

    if smtp_port == 465:
        with smtplib.SMTP_SSL(smtp_server, smtp_port, context=ssl.create_default_context(), timeout=15) as server:
            server.login(sender_email, sender_password)
            server.send_message(msg)
    else:
        with smtplib.SMTP(smtp_server, smtp_port, timeout=15) as server:
            server.starttls(context=ssl.create_default_context())
            server.login(sender_email, sender_password)
            server.send_message(msg)

@auth_bp.route('/forgot-password', methods=['POST'])
@auth_bp.route('/resend-otp', methods=['POST'])
def forgot_password():
    data = request.get_json(silent=True) or {}
    if not data:
        return jsonify({"error": "No data provided"}), 400
    
    delivery_method = (data.get('delivery_method') or 'email').strip().lower()
    identifier = (data.get('email') or data.get('phone') or data.get('identifier') or '').strip()
    
    if not identifier:
        return jsonify({"error": "Please enter your registered personal email address or mobile phone number"}), 400
        
    if '@' in identifier and not is_valid_email(identifier.lower()):
        return jsonify({"error": "Please enter a valid email address (e.g. name@example.com)"}), 400
    user, clean_phone = _find_user_by_identifier(identifier)
        
    if not user:
        return jsonify({"error": "No account found matching that email address or phone number"}), 404

    use_sms = delivery_method == 'sms' or bool(clean_phone and delivery_method != 'email')
    target_phone = (getattr(user, 'phone', None) or clean_phone) if use_sms else ''
    if use_sms and not target_phone:
        return jsonify({
            "error": "No mobile phone number is registered for this account. Please use Email Inbox recovery instead."
        }), 400
        
    otp = generate_otp()
    user.reset_otp = otp
    user.reset_otp_expiry = datetime.datetime.utcnow() + datetime.timedelta(minutes=15)
    user.save()
    dump_mock_db()

    # Route via SMS if requested or phone number provided directly
    if use_sms:
        try:
            send_real_sms(target_phone, otp)
        except Exception as sms_err:
            user.reset_otp = None
            user.reset_otp_expiry = None
            user.save()
            dump_mock_db()
            return jsonify({"error": f"Failed to deliver SMS to your mobile phone: {str(sms_err)}"}), 503

        return jsonify({
            "message": f"A 6-digit OTP verification code has been sent via SMS to your mobile phone ({target_phone}). Check your messages and enter the code below to recover your password.",
            "delivery_method": "sms",
            "identifier": target_phone
        }), 200

    # Route via Email
    try:
        base_url = request.host_url.rstrip('/')
        send_real_email(user.email, otp, base_url=base_url)
    except Exception as exc:
        user.reset_otp = None
        user.reset_otp_expiry = None
        user.save()
        dump_mock_db()

        if isinstance(exc, RuntimeError):
            current_app.logger.error("Password reset email configuration error: %s", exc)
            return jsonify({"error": str(exc)}), 503
        elif isinstance(exc, smtplib.SMTPAuthenticationError) or "BadCredentials" in str(exc) or "Username and Password not accepted" in str(exc):
            current_app.logger.exception("Password reset email authentication failed")
            delivery_error = (
                "Email delivery failed: Gmail requires a 16-character Google App Password (not your regular account password). "
                "Go to myaccount.google.com -> Security -> 2-Step Verification -> App Passwords, generate a 16-character password, "
                "paste it into .env as MAIL_PASSWORD, and restart the app."
            )
        elif isinstance(exc, smtplib.SMTPServerDisconnected):
            current_app.logger.exception("SMTP server disconnected during password reset email delivery")
            delivery_error = (
                "The email server closed the connection during delivery. For Gmail, check that "
                "MAIL_USERNAME is your full Gmail address and MAIL_PASSWORD is a valid "
                "16-character Google App Password without spaces. Save .env and restart the app."
            )
        else:
            current_app.logger.exception("Password reset email delivery failed")
            delivery_error = f"The email provider could not deliver the reset email: {str(exc)}. Check your SMTP settings and try again."

        return jsonify({"error": delivery_error}), 503

    return jsonify({
        "message": f"A 6-digit verification code has been sent directly to your personal email inbox ({user.email}). Check your inbox and spam folder, then enter the OTP below to recover your password.",
        "delivery_method": "email",
        "email": user.email
    }), 200

@auth_bp.route('/verify-reset-otp', methods=['POST'])
def verify_reset_otp():
    data = request.get_json(silent=True) or {}
    identifier = (data.get('email') or data.get('identifier') or data.get('phone') or '').strip()
    otp = (data.get('otp') or '').strip()
    password = data.get('password')
    confirm_password = data.get('confirm_password')
    
    if not identifier or not otp or not password:
        return jsonify({"error": "Email/Phone, OTP, and New Password are required"}), 400
        
    if confirm_password is not None and password != confirm_password:
        return jsonify({"error": "Passwords do not match"}), 400

    if len(password) < 6:
        return jsonify({"error": "Password must be at least 6 characters long"}), 400
        
    user, _ = _find_user_by_identifier(identifier)
            
    if not user:
        return jsonify({"error": "No account found matching this email or phone"}), 400
        
    if not user.reset_otp or not secrets.compare_digest(str(user.reset_otp).strip(), otp):
        return jsonify({"error": "Invalid OTP. Please check the 6-digit code received in your personal email or mobile phone."}), 400
        
    if user.reset_otp_expiry and datetime.datetime.utcnow() > user.reset_otp_expiry:
        return jsonify({"error": "OTP has expired. Please click Resend OTP to request a new code."}), 400
        
    hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
    user.password = hashed_password
    user.reset_otp = None
    user.reset_otp_expiry = None
    user.save()
    dump_mock_db()
    
    return jsonify({"message": "Your password has been successfully updated! You can now log in with your new password."}), 200
