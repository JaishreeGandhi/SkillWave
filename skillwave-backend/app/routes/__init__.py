# Routes package
from .auth import auth_bp
from .jobs import jobs_bp
from .analytics import analytics_bp
from .users import users_bp
from .syllabus import syllabus_bp

__all__ = ['auth_bp', 'jobs_bp', 'analytics_bp', 'users_bp', 'syllabus_bp']
