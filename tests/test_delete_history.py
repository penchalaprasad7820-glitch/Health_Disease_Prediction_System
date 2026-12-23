import sys
import os
from unittest.mock import MagicMock
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.app import app
from backend.routes import prediction_routes


@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.config['LOGIN_DISABLED'] = False
    with app.test_client() as test_client:
        yield test_client
    app.config['LOGIN_DISABLED'] = False


def test_unauthorized_delete_redirects(client):
    app.config['LOGIN_DISABLED'] = False
    response = client.delete('/api/predictions/history/some_id')
    assert response.status_code in [302, 401]


def test_unauthorized_clear_redirects(client):
    app.config['LOGIN_DISABLED'] = False
    response = client.delete('/api/predictions/history/clear')
    assert response.status_code in [302, 401]


def test_delete_single_history_success(client, monkeypatch):
    app.config['LOGIN_DISABLED'] = True
    mock_user = MagicMock()
    mock_user.id = "user123"
    mock_user.role = "Doctor"
    mock_user.is_authenticated = True

    mock_history = MagicMock()
    mock_history.id = "hist123"
    mock_history.user_id = mock_user
    mock_history.patient_info.name = "John Doe"

    query = MagicMock()
    query.first.return_value = mock_history
    monkeypatch.setattr(prediction_routes.PredictionHistory, 'objects', MagicMock(return_value=query))
    monkeypatch.setattr(prediction_routes, 'current_user', mock_user)
    monkeypatch.setattr(prediction_routes, 'dump_mock_db', MagicMock())

    response = client.delete('/api/predictions/history/hist123')
    assert response.status_code == 200
    data = response.get_json()
    assert 'deleted successfully' in data['message']
    assert data['id'] == 'hist123'
    mock_history.delete.assert_called_once()


def test_delete_single_history_not_found(client, monkeypatch):
    app.config['LOGIN_DISABLED'] = True
    mock_user = MagicMock()
    mock_user.id = "user123"
    mock_user.role = "Doctor"
    mock_user.is_authenticated = True

    query = MagicMock()
    query.first.return_value = None
    monkeypatch.setattr(prediction_routes.PredictionHistory, 'objects', MagicMock(return_value=query))
    monkeypatch.setattr(prediction_routes, 'current_user', mock_user)

    response = client.delete('/api/predictions/history/nonexistent_id')
    assert response.status_code == 404
    assert 'not found' in response.get_json()['error'].lower()


def test_delete_history_unauthorized_user(client, monkeypatch):
    app.config['LOGIN_DISABLED'] = True
    # Regular user trying to delete someone else's record
    mock_user = MagicMock()
    mock_user.id = "user123"
    mock_user.role = "User"
    mock_user.is_authenticated = True

    mock_owner = MagicMock()
    mock_owner.id = "other_user_456"

    mock_history = MagicMock()
    mock_history.id = "hist123"
    mock_history.user_id = mock_owner
    mock_history.patient_info.name = "Jane Doe"

    query = MagicMock()
    query.first.return_value = mock_history
    monkeypatch.setattr(prediction_routes.PredictionHistory, 'objects', MagicMock(return_value=query))
    monkeypatch.setattr(prediction_routes, 'current_user', mock_user)

    response = client.delete('/api/predictions/history/hist123')
    assert response.status_code == 403
    assert 'unauthorized' in response.get_json()['error'].lower()
    mock_history.delete.assert_not_called()


def test_clear_all_history_success(client, monkeypatch):
    app.config['LOGIN_DISABLED'] = True
    mock_user = MagicMock()
    mock_user.id = "user123"
    mock_user.role = "Doctor"
    mock_user.is_authenticated = True

    mock_history1 = MagicMock()
    mock_history2 = MagicMock()

    query = MagicMock()
    query.__iter__.return_value = [mock_history1, mock_history2]
    query.count.return_value = 2

    monkeypatch.setattr(prediction_routes.PredictionHistory, 'objects', MagicMock(return_value=query))
    monkeypatch.setattr(prediction_routes, 'current_user', mock_user)
    monkeypatch.setattr(prediction_routes, 'dump_mock_db', MagicMock())

    response = client.delete('/api/predictions/history/clear')
    assert response.status_code == 200
    data = response.get_json()
    assert data['deleted_count'] == 2
    mock_history1.delete.assert_called_once()
    mock_history2.delete.assert_called_once()


def test_clear_all_history_delete_alias(client, monkeypatch):
    app.config['LOGIN_DISABLED'] = True
    mock_user = MagicMock()
    mock_user.id = "user123"
    mock_user.role = "Doctor"
    mock_user.is_authenticated = True

    mock_history1 = MagicMock()

    query = MagicMock()
    query.__iter__.return_value = [mock_history1]
    query.count.return_value = 1

    monkeypatch.setattr(prediction_routes.PredictionHistory, 'objects', MagicMock(return_value=query))
    monkeypatch.setattr(prediction_routes, 'current_user', mock_user)
    monkeypatch.setattr(prediction_routes, 'dump_mock_db', MagicMock())

    response = client.delete('/api/predictions/history/delete')
    assert response.status_code == 200
    data = response.get_json()
    assert data['deleted_count'] == 1
    mock_history1.delete.assert_called_once()


def test_dashboard_page_has_delete_history_button(client):
    app.config['LOGIN_DISABLED'] = True
    response = client.get('/dashboard')
    assert response.status_code == 200
    assert b'id="delete-history-btn"' in response.data
    assert b'Delete History' in response.data
