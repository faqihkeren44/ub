from fastapi import APIRouter, Depends, Request, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from fastapi.templating import Jinja2Templates
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from sqlalchemy import or_
from datetime import datetime, timedelta
from passlib.context import CryptContext
from app.core.config import SECRET_KEY
from jose import jwt, ExpiredSignatureError, JWTError
from app import database, models
from app.core import security
from app.core.config import SECRET_KEY, IS_PRODUCTION


# ============================================================
# Custom exception untuk redirect autentikasi.
# Digunakan agar FastAPI dapat mengembalikan RedirectResponse
# dari dependency injection dengan benar (raise, bukan return).
# FastAPI TIDAK otomatis return Response object dari dependency;
# endpoint akan menerimanya sebagai parameter biasa → crash.
# ============================================================
class RedirectException(Exception):
    """Exception yang dikonversi menjadi RedirectResponse oleh handler di main.py."""
    def __init__(self, url: str, status_code: int = 303, delete_cookies: list = None):
        self.url = url
        self.status_code = status_code
        self.delete_cookies = delete_cookies or []


router = APIRouter(
    prefix="/auth",
    tags=['Authentication']
)

templates = Jinja2Templates(directory="templates")


def verify_admin(
    request: Request,
    db: Session = Depends(database.get_db)
):
    """
    Dependency untuk endpoint admin.
    Mengembalikan objek Admin jika terautentikasi.
    Melempar RedirectException jika tidak terautentikasi.
    """
    token_cookie = request.cookies.get("access_token")

    if not token_cookie:
        raise RedirectException(url="/auth/login?msg=not_login")

    try:
        token = token_cookie.replace("Bearer ", "")
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])

        admin_identifier = payload.get("sub")
        role = payload.get("role")

        if role != "superadmin":
            raise RedirectException(url="/auth/login?msg=not_login")

        admin = (
            db.query(models.Admin)
            .filter(models.Admin.admin_id == admin_identifier)
            .first()
        )

        if not admin:
            print(f"LOG: Admin dengan ID {admin_identifier} tidak ada di database!")
            raise RedirectException(
                url="/auth/login?msg=admin_not_found",
                delete_cookies=["access_token"]
            )

        return admin

    except RedirectException:
        raise

    except ExpiredSignatureError:
        raise RedirectException(
            url="/auth/login?msg=expired",
            delete_cookies=["access_token"]
        )

    except JWTError as e:
        print(f"LOG JWT ERROR: {e}")
        raise RedirectException(url="/auth/login?msg=error")


def verify_user(request: Request, db: Session = Depends(database.get_db)):
    token_cookie = request.cookies.get("access_token")
    if not token_cookie:
        raise RedirectException(url="/auth/login?msg=not_login")
    try:
        payload = jwt.decode(token_cookie.removeprefix("Bearer "),
                             SECRET_KEY, algorithms=["HS256"])
        if payload.get("role") != "user":
            raise RedirectException(url="/auth/login?msg=not_login")
        member_pk = int(payload["sub"])
    except ExpiredSignatureError:
        raise RedirectException(url="/auth/login?msg=expired",
                                delete_cookies=["access_token"])
    except (JWTError, KeyError, ValueError):
        raise RedirectException(url="/auth/login?msg=invalid",
                                delete_cookies=["access_token"])

    member = db.get(models.Member, member_pk)
    if not member or member.member_status != models.MemberStatus.ACTIVE:
        raise RedirectException(url="/auth/login?msg=invalid",
                                delete_cookies=["access_token"])
    return member

def verify_member(member=Depends(verify_user)):
    """Untuk halaman anggota: password sementara harus sudah diganti."""
    if member.must_change_password:
        raise RedirectException(url="/users/change-password")
    return member

import time
MAX_ATTEMPTS, WINDOW = 5, 300
_attempts: dict[str, list[float]] = {}

def check_rate_limit(key: str) -> None:
    now = time.time()
    recent = [t for t in _attempts.get(key, []) if now - t < WINDOW]
    if len(recent) >= MAX_ATTEMPTS:
        raise HTTPException(status_code=429,
                            detail="Terlalu banyak percobaan. Coba lagi 5 menit.")
    _attempts[key] = recent + [now]

@router.get("/login", response_class=HTMLResponse)
def login_page(request: Request, msg: str = None, status: str = "peringatan"):
    display_message = ""
    tipe_pesan = status

    if msg == "success_logout":
        display_message = "Anda telah berhasil keluar secara aman."
        tipe_pesan = "sukses"
    elif msg == "not_login":
        display_message = "Silahkan Login terlebih dahulu."
    elif msg == "invalid":
        display_message = "Username atau Password salah. Silahkan coba kembali."
    elif msg == "expired":
        display_message = "Sesi Anda telah berakhir demi keamanan. Silakan masuk kembali."
    elif msg == "registered":
        display_message = "Pendaftaran berhasil. Tunggu persetujuan pengurus."
        tipe_pesan = "sukses"
    elif msg:
        display_message = "Silahkan coba login kembali."

    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={
            "pesan": display_message,
            "status": tipe_pesan
        }
    )


@router.post("/login")
def login_user(
    request: Request,
    response: Response,
    user_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(database.get_db),
):
    attempt_key = f"{request.client.host}:{user_data.username}"
    check_rate_limit(attempt_key)

    # Pengecekan Admin
    admin = db.query(models.Admin).filter(models.Admin.admin_id == user_data.username).first()

    if admin:
        if security.verify_password(user_data.password, admin.hashed_password):
            _attempts.pop(attempt_key, None)
            exp = datetime.utcnow() + timedelta(minutes=30)
            payload = {"sub": str(admin.admin_id), "role": "superadmin", "exp": exp}
            token = jwt.encode(payload, SECRET_KEY, algorithm="HS256")
            response = RedirectResponse(url="/admin/dashboard", status_code=303)
            response.set_cookie(
                key="access_token",
                value=f"Bearer {token}",
                httponly=True,
                secure=IS_PRODUCTION,
                samesite="lax",
                max_age=1800,
            )
            return response

    # Pengecekan Anggota
    user = db.query(models.Member).filter(
        or_(
            models.Member.identity_number == user_data.username,
            models.Member.member_id == user_data.username,
        )
    ).first()

    if (
        user is None
        or not user.hashed_password
        or user.member_status != models.MemberStatus.ACTIVE
        or not security.verify_password(user_data.password, user.hashed_password)
    ):
        return RedirectResponse(url="/auth/login?msg=invalid", status_code=303)

    _attempts.pop(attempt_key, None)
    exp = datetime.utcnow() + timedelta(minutes=30)
    payload = {"sub": str(user.id), "role": "user", "exp": exp}
    token = jwt.encode(payload, SECRET_KEY, algorithm="HS256")

    response = RedirectResponse(url="/dashboard/me", status_code=303)
    response.set_cookie(
        key="access_token",
        value=f"Bearer {token}",
        httponly=True,
        secure=IS_PRODUCTION,
        samesite="lax",
        max_age=1800,
    )

    return response

@router.get("/logout")
def logout():
    response = RedirectResponse(url="/auth/login?msg=success_logout", status_code=303)
    response.delete_cookie("access_token")
    return response