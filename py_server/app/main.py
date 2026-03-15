from fastapi import FastAPI
from app.api import endpoints, auth

app = FastAPI()
app.include_router(auth.router)
app.include_router(endpoints.router)