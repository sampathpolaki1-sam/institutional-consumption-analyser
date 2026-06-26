import os
import sys
from pathlib import Path

# Add the backend folder to the Python path so imports work
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR / "backend"))

# Import the Flask app defined in backend/app.py
from backend.app import app

# Export the Flask app as the Vercel handler
handler = app
