import sys
import os
import pytest
from flask_bcrypt import Bcrypt

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.app import app
from backend.models.user import User

@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.config['WTF_CSRF_ENABLED'] = False
    
    with app.test_client() as test_client:
        yield test_client

def test_index_page(client):
    response = client.get('/')
    assert response.status_code == 200
    assert b'MediPredict AI' in response.data or b'Login' in response.data

def test_login_page(client):
    response = client.get('/login')
    assert response.status_code == 200
    assert b'Login' in response.data

def test_register_page(client):
    response = client.get('/register')
    assert response.status_code == 200
    assert b'Register' in response.data or b'Create Account' in response.data

def test_auth_login_validation(client):
    # Empty payload should return 400
    response = client.post('/api/auth/login', json={})
    assert response.status_code == 400
    assert b'error' in response.data

def test_unauthorized_dashboard_redirects(client):
    response = client.get('/dashboard')
    assert response.status_code == 302
    assert '/login' in response.headers.get('Location', '')
