# main.py for Railway rembg service
# This file is the entrypoint for Railway deployment

from app import app

# Railway will use: uvicorn main:app --host 0.0.0.0 --port $PORT
