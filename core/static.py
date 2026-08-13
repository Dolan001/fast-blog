from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

def register_static(app: FastAPI):
    app.mount("/static", StaticFiles(directory="static"), name="static")
    app.mount("/media", StaticFiles(directory="media"), name="media")