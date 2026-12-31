from datetime import date
from fastapi import APIRouter, Request, Depends, Form, File, UploadFile
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from .auth import verify_member
from .. import models, database

from app.utils.storage import get_signed_url, upload_image, delete_image

router = APIRouter(
    prefix="/dashboard",
    tags=["Member Area"]
)

templates = Jinja2Templates(directory="templates")

@router.get("/me", response_class=HTMLResponse)
def get_me(request: Request, member: models.Member = Depends(verify_member)):
    photo_url = get_signed_url(member.photo, "member-photo") if member.photo else None
    return templates.TemplateResponse(
        request=request, name="member/dashboard.html",
        context={"member": member, "photo_url": photo_url})

@router.get("/profile", response_class=HTMLResponse)
def profile(
    request: Request,
    member: models.Member = Depends(verify_member),
):
    photo_url = None

    if member.photo:
        photo_url = get_signed_url(member.photo, "member-photo")

    return templates.TemplateResponse(
        request=request,
        name="member/profile.html",
        context={ 
        "member": member,
        "photo_url": photo_url
        }
    )

@router.get("/edit-profile", response_class=HTMLResponse)
def change_profile_page(
    request: Request,
    member: models.Member = Depends(verify_member),
):
    return templates.TemplateResponse(
        request=request,
        name="member/change_profile.html",
        context={
            "member": member
        }
    )

@router.post("/edit-profile")
def edit_profile(
    request: Request,
    full_name: str = Form(...),
    birth_place: str = Form(...),
    birth_date: date = Form(...),
    gender: str = Form(...),
    address: str = Form(...),
    phone_number: str = Form(...),
    spouse_name: str = Form(""),
    job: str = Form(...),
    member: models.Member = Depends(verify_member),
    db: Session = Depends(database.get_db)
):
    member.full_name = full_name
    member.birth_place = birth_place
    member.birth_date = birth_date
    member.gender = gender
    member.address = address
    member.phone_number = phone_number
    member.spouse_name = spouse_name
    member.job = job

    db.commit()

    return RedirectResponse(
        "/dashboard/me",
        status_code=303
    )

@router.post("/profile/photo")
async def update_photo(
    photo: UploadFile = File(...),
    db: Session = Depends(database.get_db),
    member: models.Member = Depends(verify_member)
):
    old_path = member.photo
    member.photo = await upload_image(photo, "member-photo")
    db.commit()
    delete_image(old_path, "member-photo")

    return RedirectResponse(
        "/dashboard/me",
        status_code=303
    )

# https://chwgvqetsfxcedlkztky.supabase.co/storage/v1/object/public/member-photo/member/cf668b06-85b8-4bcc-95da-25f9d0723725.png
# member/e44113b1-2882-4963-8f75-14e9a47e73b2.png
# member/cf668b06-85b8-4bcc-95da-25f9d0723725.png