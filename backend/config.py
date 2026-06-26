import os
try:
    from dotenv import load_dotenv  # type: ignore
    load_dotenv()
except ImportError:
    pass

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'ganga-maxx-marketplace-secret-key-12345')
    
    if os.environ.get('VERCEL'):
        import tempfile
        import shutil
        backend_dir = os.path.dirname(os.path.abspath(__file__))
        src_db = os.path.join(backend_dir, 'database.db')
        dest_db = os.path.join(tempfile.gettempdir(), 'database.db')
        try:
            if os.path.exists(src_db) and not os.path.exists(dest_db):
                shutil.copy2(src_db, dest_db)
            if os.path.exists(dest_db):
                SQLALCHEMY_DATABASE_URI = f"sqlite:///{dest_db}"
            else:
                SQLALCHEMY_DATABASE_URI = f"sqlite:///file:{src_db}?mode=ro&uri=true"
        except Exception as e:
            # Fallback to read-only database in case of copy errors
            SQLALCHEMY_DATABASE_URI = f"sqlite:///file:{src_db}?mode=ro&uri=true"
    else:
        # Read database URL, handle Neon / Render postgres:// vs postgresql:// protocol differences
        raw_db_url = os.environ.get('DATABASE_URL')
        if raw_db_url:
            if raw_db_url.startswith('postgres://'):
                SQLALCHEMY_DATABASE_URI = raw_db_url.replace('postgres://', 'postgresql://', 1)
            else:
                SQLALCHEMY_DATABASE_URI = raw_db_url
        else:
            # Fallback to local SQLite database in the backend directory
            backend_dir = os.path.dirname(os.path.abspath(__file__))
            SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.path.join(backend_dir, 'database.db')}"
        
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # API key for Google Gemini (optional AI Insights component)
    GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY')
