import sys
import os
import re
from unittest.mock import MagicMock
from urllib.parse import parse_qs, urlparse
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.app import app
from backend.routes import auth_routes


@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as test_client:
        yield test_client


def mock_user_lookup(monkeypatch, user):
    query = MagicMock()
    query.first.return_value = user
    monkeypatch.setattr(auth_routes.User, 'objects', MagicMock(return_value=query))


def test_forgot_password_sends_otp_by_email(client, monkeypatch):
    user = MagicMock()
    user.email = 'user@example.com'
    user.phone = None
    mock_user_lookup(monkeypatch, user)
    monkeypatch.setattr(auth_routes, 'dump_mock_db', MagicMock())
    send_email = MagicMock()
    monkeypatch.setattr(auth_routes, 'send_real_email', send_email)

    response = client.post('/api/auth/forgot-password', json={'email': 'user@example.com'})

    assert response.status_code == 200
    assert 'dev_otp' not in response.get_json()
    send_email.assert_called_once()
    sent_email, otp = send_email.call_args.args
    assert sent_email == 'user@example.com'
    assert len(otp) == 6
    assert user.reset_otp == otp
    assert user.reset_otp_expiry is not None


def test_forgot_password_clears_otp_when_email_delivery_fails(client, monkeypatch):
    user = MagicMock()
    mock_user_lookup(monkeypatch, user)
    monkeypatch.setattr(auth_routes, 'dump_mock_db', MagicMock())
    monkeypatch.setattr(
        auth_routes,
        'send_real_email',
        MagicMock(
            side_effect=RuntimeError(
                "Email delivery is not configured. Add MAIL_USERNAME and MAIL_PASSWORD "
                "to your .env file, then restart the app."
            )
        ),
    )

    response = client.post('/api/auth/forgot-password', json={'email': 'user@example.com'})

    assert response.status_code == 503
    assert 'MAIL_USERNAME and MAIL_PASSWORD' in response.get_json()['error']
    assert user.reset_otp is None
    assert user.reset_otp_expiry is None
    assert user.save.call_count == 2


def test_forgot_password_explains_smtp_disconnect(client, monkeypatch):
    user = MagicMock()
    mock_user_lookup(monkeypatch, user)
    monkeypatch.setattr(auth_routes, 'dump_mock_db', MagicMock())
    monkeypatch.setattr(
        auth_routes,
        'send_real_email',
        MagicMock(side_effect=auth_routes.smtplib.SMTPServerDisconnected()),
    )

    response = client.post('/api/auth/forgot-password', json={'email': 'user@example.com'})

    assert response.status_code == 503
    assert '16-character Google App Password' in response.get_json()['error']
    assert user.reset_otp is None
    assert user.reset_otp_expiry is None


def test_send_real_email_uses_configured_smtp_and_encodes_reset_url(monkeypatch):
    monkeypatch.setenv('MAIL_USERNAME', 'sender@example.com')
    monkeypatch.setenv('MAIL_PASSWORD', 'test-app-password')
    monkeypatch.setenv('MAIL_SERVER', 'smtp.example.com')
    monkeypatch.setenv('MAIL_PORT', '2525')

    smtp_server = MagicMock()
    smtp_context = MagicMock()
    smtp_context.__enter__.return_value = smtp_server
    monkeypatch.setattr(auth_routes.smtplib, 'SMTP', MagicMock(return_value=smtp_context))

    auth_routes.send_real_email(
        'user+alias@example.com',
        '123456',
        base_url='https://health.example.com',
    )

    auth_routes.smtplib.SMTP.assert_called_once_with('smtp.example.com', 2525, timeout=15)
    smtp_server.starttls.assert_called_once()
    smtp_server.login.assert_called_once_with('sender@example.com', 'test-app-password')
    message = smtp_server.send_message.call_args.args[0]
    html_body = message.get_payload()[1].get_payload(decode=True).decode()
    reset_link = urlparse(re.search(r'href="([^"]+)"', html_body).group(1))
    query = parse_qs(reset_link.query)
    assert reset_link.scheme == 'https'
    assert reset_link.netloc == 'health.example.com'
    assert query == {'email': ['user+alias@example.com'], 'otp': ['123456']}


def test_gmail_requires_full_address_and_sixteen_character_app_password(monkeypatch):
    monkeypatch.setenv('MAIL_USERNAME', 'sender@gmail.com')
    monkeypatch.setenv('MAIL_PASSWORD', 'too-short-12')
    monkeypatch.delenv('MAIL_SERVER', raising=False)
    smtp = MagicMock()
    monkeypatch.setattr(auth_routes.smtplib, 'SMTP', smtp)

    with pytest.raises(RuntimeError, match='16-character Google App Password'):
        auth_routes.send_real_email('user@example.com', '123456')

    smtp.assert_not_called()


def test_gmail_app_password_whitespace_is_removed(monkeypatch):
    monkeypatch.setenv('MAIL_USERNAME', 'sender@gmail.com')
    monkeypatch.setenv('MAIL_PASSWORD', 'abcd efgh ijkl mnop')
    monkeypatch.delenv('MAIL_SERVER', raising=False)
    smtp_server = MagicMock()
    smtp_context = MagicMock()
    smtp_context.__enter__.return_value = smtp_server
    monkeypatch.setattr(auth_routes.smtplib, 'SMTP', MagicMock(return_value=smtp_context))

    auth_routes.send_real_email('user@example.com', '123456')

    smtp_server.login.assert_called_once_with('sender@gmail.com', 'abcdefghijklmnop')


def test_resend_otp_sends_new_otp_by_email(client, monkeypatch):
    user = MagicMock()
    user.email = 'user@example.com'
    user.phone = None
    mock_user_lookup(monkeypatch, user)
    monkeypatch.setattr(auth_routes, 'dump_mock_db', MagicMock())
    send_email = MagicMock()
    monkeypatch.setattr(auth_routes, 'send_real_email', send_email)

    response = client.post('/api/auth/resend-otp', json={'email': 'user@example.com'})

    assert response.status_code == 200
    send_email.assert_called_once()
    sent_email, otp = send_email.call_args.args
    assert sent_email == 'user@example.com'
    assert len(otp) == 6
    assert user.reset_otp == otp


def test_verify_reset_otp_success_updates_password(client, monkeypatch):
    import datetime
    user = MagicMock()
    user.reset_otp = '654321'
    user.reset_otp_expiry = datetime.datetime.utcnow() + datetime.timedelta(minutes=10)
    mock_user_lookup(monkeypatch, user)
    monkeypatch.setattr(auth_routes, 'dump_mock_db', MagicMock())

    response = client.post('/api/auth/verify-reset-otp', json={
        'email': 'user@example.com',
        'otp': '654321',
        'password': 'brandnewpassword123',
        'confirm_password': 'brandnewpassword123'
    })

    assert response.status_code == 200
    assert 'successfully updated' in response.get_json()['message']
    assert user.reset_otp is None
    user.save.assert_called_once()


def test_verify_reset_otp_invalid_otp_fails(client, monkeypatch):
    import datetime
    user = MagicMock()
    user.reset_otp = '654321'
    user.reset_otp_expiry = datetime.datetime.utcnow() + datetime.timedelta(minutes=10)
    mock_user_lookup(monkeypatch, user)

    response = client.post('/api/auth/verify-reset-otp', json={
        'email': 'user@example.com',
        'otp': '999999',
        'password': 'brandnewpassword123'
    })

    assert response.status_code == 400
    assert 'Invalid OTP' in response.get_json()['error']


def test_forgot_password_page_renders_email_and_resend_elements(client):
    response = client.get('/forgot-password')
    assert response.status_code == 200
    assert b'id="send-otp-btn"' in response.data
    assert b'id="resend-otp-btn"' in response.data
    assert b'Personal Email' in response.data


def test_forgot_password_sms_without_registered_phone_returns_400(client, monkeypatch):
    user = MagicMock()
    user.email = 'user@example.com'
    user.phone = None
    mock_user_lookup(monkeypatch, user)

    response = client.post('/api/auth/forgot-password', json={
        'delivery_method': 'sms',
        'identifier': 'user@example.com'
    })

    assert response.status_code == 400
    assert 'No mobile phone number' in response.get_json()['error']
    user.save.assert_not_called()


def test_forgot_password_username_with_digits_routes_by_email(client, monkeypatch):
    user = MagicMock()
    user.email = 'jack21@example.com'
    user.phone = '+15551234567'
    mock_user_lookup(monkeypatch, user)
    monkeypatch.setattr(auth_routes, 'dump_mock_db', MagicMock())
    send_email = MagicMock()
    send_sms = MagicMock()
    monkeypatch.setattr(auth_routes, 'send_real_email', send_email)
    monkeypatch.setattr(auth_routes, 'send_real_sms', send_sms)

    response = client.post('/api/auth/forgot-password', json={
        'delivery_method': 'email',
        'identifier': 'jack21'
    })

    assert response.status_code == 200
    send_email.assert_called_once()
    send_sms.assert_not_called()


def test_verify_reset_otp_rejects_empty_confirm_password(client, monkeypatch):
    import datetime
    user = MagicMock()
    user.reset_otp = '654321'
    user.reset_otp_expiry = datetime.datetime.utcnow() + datetime.timedelta(minutes=10)
    mock_user_lookup(monkeypatch, user)

    response = client.post('/api/auth/verify-reset-otp', json={
        'email': 'user@example.com',
        'otp': '654321',
        'password': 'brandnewpassword123',
        'confirm_password': ''
    })

    assert response.status_code == 400
    assert 'do not match' in response.get_json()['error']


def test_register_saves_normalized_phone(client, monkeypatch):
    empty_query = MagicMock()
    empty_query.first.return_value = None
    monkeypatch.setattr(auth_routes, 'dump_mock_db', MagicMock())
    created = {}

    def fake_user(**kwargs):
        created.update(kwargs)
        return MagicMock()

    monkeypatch.setattr(auth_routes, 'User', MagicMock(side_effect=fake_user, objects=MagicMock(return_value=empty_query)))

    response = client.post('/api/auth/register', json={
        'username': 'phoneuser',
        'email': 'phoneuser@example.com',
        'phone': '+1 (555) 234-5678',
        'password': 'password123',
        'role': 'User'
    })

    assert response.status_code == 201
    assert created['phone'] == '+15552345678'
