import os
import sys

# Add parent directory to path so we can import backend packages
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.app import app
from backend.seed import seed_database

if __name__ == '__main__':
    print("Manually triggering database seeding...")
    seed_database(app)
    print("Database seeded successfully!")
