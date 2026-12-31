from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text
from app.database import engine, SessionLocal, Base
from .routers import admin, products, auth, users, members
import sys

Base.metadata.create_all(bind=engine)

app = FastAPI ()

@app.exception_handler(auth.RedirectException)
def handle_redirect(request: Request, exc: auth.RedirectException):
    response = RedirectResponse(exc.url, status_code=exc.status_code)
    for name in exc.delete_cookies:
        response.delete_cookie(name)
    return response

templates = Jinja2Templates(directory="templates")

app.mount("/static", StaticFiles(directory="static"), name="static")

app.include_router(products.router)
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(members.router)
app.include_router(admin.router)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/", response_class=HTMLResponse)
def root(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html"
    )

@app.get("/privacy_policy", response_class=HTMLResponse)
def privacy_policy(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="privacy_policy.html"
    )

@app.get("/health")
def health_check():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return {"status": "ok", "database": "connected"}
    except Exception as e:
        return {"status": "error", "database": "disconnected"}