import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.app import app

if __name__ == '__main__':
    client = app.test_client()
    res = client.get('/api/dashboard')
    print("STATUS CODE:", res.status_code)
    print("RESPONSE BODY:")
    print(res.data.decode('utf-8', errors='ignore'))
