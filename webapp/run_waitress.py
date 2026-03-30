"""
Waitress WSGI Server for BirdNest Flask Application
Run this script to start the production server on port 8080
"""
import os
import sys

# Set environment variables
os.environ['FLASK_APP'] = 'app.py'
os.environ['FLASK_ENV'] = 'production'
os.environ['BIRDNEST_MODEL_PATH'] = r'C:\projects\birdnest\models\best.pt'
os.environ['BIRDNEST_YOLOV5_DIR'] = r'C:\projects\birdnest\yolov5'
os.environ['BIRDNEST_CONF'] = '0.25'
os.environ['BIRDNEST_IMG_SIZE'] = '1280'

# Import app
from app import app

if __name__ == '__main__':
    from waitress import serve
    
    print("=" * 60)
    print("BirdNest Flask Application - Waitress Server")
    print("=" * 60)
    print(f"Server starting on http://127.0.0.1:8080")
    print(f"Model: {os.environ.get('BIRDNEST_MODEL_PATH')}")
    print(f"YOLOv5: {os.environ.get('BIRDNEST_YOLOV5_DIR')}")
    print("Press CTRL+C to stop")
    print("=" * 60)
    
    # Start server
    serve(
        app,
        host='127.0.0.1',
        port=8080,
        threads=4,
        url_scheme='http',
        channel_timeout=300
    )

