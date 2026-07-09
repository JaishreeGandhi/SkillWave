"""
WSGI entry point for production deployment (Gunicorn)
"""
import os
from dotenv import load_dotenv

load_dotenv()

from app import create_app

app = create_app(os.getenv('FLASK_ENV', 'production'))

if __name__ == "__main__":
    app.run()
