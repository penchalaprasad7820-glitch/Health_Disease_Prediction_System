"""
MediPredict AI - Application Runner
Run this to start the local development server:
    python run.py
"""
import os
import sys

# Add project root to sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from backend.app import app

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    print(f"\n=======================================================")
    print(f" MediPredict AI - Disease Prediction System Starting")
    print(f" Frontend: ./frontend/ (templates & static assets)")
    print(f" Backend : ./backend/  (Flask APIs, ML & DB services)")
    print(f" Server  : http://localhost:{port}")
    print(f"=======================================================\n")
    app.run(debug=True, port=port, use_reloader=False)
