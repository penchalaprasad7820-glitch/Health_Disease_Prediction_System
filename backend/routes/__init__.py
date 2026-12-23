from .auth_routes import auth_bp, bcrypt
from .prediction_routes import prediction_bp

__all__ = ['auth_bp', 'bcrypt', 'prediction_bp']
