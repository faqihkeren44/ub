from datetime import date, datetime
from io import BytesIO
import logging
from typing import Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, Response, UploadFile
from fastapi.responses import HTMLResponse, RedirectResponse, StreamingResponse
from fastapi.templating import Jinja2Templates
import pandas as pd
from psycopg2 import IntegrityError
from sqlalchemy.exc import IntegrityError
from sqlalchemy import extract
from sqlalchemy.orm import Session

from app import database, models
from app.core import password, security
from app.services.member_import import _clean_import_value, _prepare_import_dataframe
from app.services.member_export import build_members_excel
from app.services.pdf_generator import generate_member_pdf
from app.utils.storage import delete_image, get_signed_url, upload_image
from .auth import verify_admin

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/admin",
    tags=['Admin Dashboard'],
    dependencies=[Depends(verify_admin)]
)

templates = Jinja2Templates(directory="templates")

# ==========================================================
# DASHBOARD ADMIN
# ==========================================================
@router.get("/dashboard", response_class=HTMLResponse)
def admin_dashboard(
    request: Request,
    db: Session = Depends(database.get_db),
    msg: str = None,
    admin: models.Admin = Depends(verify_admin)
):
    message = ""
    if msg == "success":
        message = "Anggota sudah disetujui"

    registers = (
        db.query(models.Member)
        .filter(models.Member.member_status == models.MemberStatus.PENDING)
        .order_by(models.Member.submitted_at.desc())
        .limit(5)
        .all()
    )

    all_members = (
        db.query(models.Member)
        .filter(extract("year", models.Member.approved_at) == datetime.now().year)
        .order_by(models.Member.approved_at.desc())
        .limit(5)
        .all()
    )

    # Menghitung total member aktif
    total_active_members = (
        db.query(models.Member)
        .filter(models.Member.member_status == models.MemberStatus.ACTIVE) # sesuaikan jika namanya ACTIVE
        .count()
    )

    # Menghitung total member tidak aktif / pending / ditolak
    total_inactive_members = (
        db.query(models.Member)
        .filter(models.Member.member_status != models.MemberStatus.ACTIVE) # selain yang aktif
        .count()
    )

    total_registers = (
        db.query(models.Member)
        .filter(models.Member.member_status == models.MemberStatus.PENDING) # selain yang aktif
        .count()
    )

    # Menghitung keseluruhan member tanpa filter status
    total_all_members = db.query(models.Member).count()

    return templates.TemplateResponse(
        request=request,
        name="admin/dashboard.html",
        context={
            "admin": admin,
            "registers": registers,
            "all_members": all_members,
            "message": message,
            "total_active": total_active_members,
            "total_inactive": total_inactive_members,
            "total_registers": total_registers,
            "total_all": total_all_members
        }
    )

@router.get("/members/list", response_class=HTMLResponse)
def members_list(
    request: Request,
    dkm_group: Optional[str] = None,
    name: Optional[str] = None,
    year: str | None = None,
    db: Session = Depends(database.get_db),
    admin: models.Admin = Depends(verify_admin)
):
    query = db.query(models.Member)
    # .filter(models.Member.member_status == models.MemberStatus.ACTIVE)

    if dkm_group:
        query = query.filter(
            models.Member.dkm_group == models.KelompokDKM[dkm_group]
        )

    if name:
        query = query.filter(
            models.Member.full_name.ilike(f"%{name}%")
        )

    # Filter tahun
    current_year = datetime.now().year
    available_years = list(range(current_year, 2019, -1))

    if not year or year == "all":
        selected_year = "all"
    else:
        if not year.isdigit():
            raise HTTPException(status_code=400, detail="Tahun tidak valid")
        selected_year = int(year)
        query = query.filter(
            extract("year", models.Member.approved_at) == selected_year
        )

    all_members = (
        query
        .order_by(models.Member.full_name.asc())
        .all()
    )

    return templates.TemplateResponse(
        request=request,
        name="admin/member_list.html",
        context={
            "admin": admin,
            "all_members": all_members,
            "dkm_groups": models.KelompokDKM,
            "selected_dkm": dkm_group,
            "selected_year": selected_year,
            "available_years": available_years,
            "search_name": name,
        }
    )

@router.get("/members/export-excel")
def export_members_excel(
    db: Session = Depends(database.get_db),
    admin: models.Admin = Depends(verify_admin),
):
    members = db.query(models.Member).all()
    output = build_members_excel(members)

    filename = f"data_member_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    headers = {
        "Content-Disposition": f'attachment; filename="{filename}"'
    }

    return StreamingResponse(
        output,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers=headers,
    )

@router.get("/members/{member_id}", response_class=HTMLResponse)
def member_detail(
    member_id: int,
    request: Request,
    db: Session = Depends(database.get_db),
    admin: models.Admin = Depends(verify_admin)
):
    member = (db.query(models.Member).filter(models.Member.id == member_id)).first()

    if not member:
        raise HTTPException(status_code=404, detail="Anggota tidak ditemukan")

    photo_url = None
    photo_ktp_url = None
    photo_kk_url = None

    if member.photo:
        photo_url = get_signed_url(member.photo, "member-photo")

    if member.photo_ktp:
        photo_ktp_url = get_signed_url(member.photo_ktp, "photo_ktp")

    if member.photo_kk:
        photo_kk_url = get_signed_url(member.photo_kk, "photo_kk")

    is_registration = (
        member.member_status == models.MemberStatus.PENDING
    )

    return templates.TemplateResponse(
        request=request,
        name="admin/member_details.html",
        context={
            "request": request,
            "admin": admin,
            "member": member,
            "photo_url": photo_url,
            "photo_ktp_url": photo_ktp_url,
            "photo_kk_url": photo_kk_url,
            "is_registration": is_registration,
        }
    )

@router.post("/members/{member_id}/photo", response_class=HTMLResponse)
async def update_photo(
    member_id: int,
    request: Request,
    db: Session = Depends(database.get_db),
    admin: models.Admin = Depends(verify_admin),
    photo: UploadFile = File(...)
):
    member = (db.query(models.Member).filter(models.Member.id == member_id)).first()

    if not member:
        raise HTTPException(status_code=404, detail="Anggota tidak ditemukan")

    old_path = member.photo
    member.photo = await upload_image(photo, "member-photo")
    db.commit()
    delete_image(old_path, "member-photo")

    return RedirectResponse(
        f"/admin/members/{member_id}",
        status_code=303
    )

# ==========================================================
# PERSETUJUAN REGISTRASI
# ==========================================================
@router.post("/members/{member_id}/approve", response_class=HTMLResponse)
def approve_registration(
    member_id: int,
    db: Session = Depends(database.get_db),
    admin: models.Admin = Depends(verify_admin)
):
    member = (
        db.query(models.Member)
        .filter(models.Member.id == member_id)
        .with_for_update()
        .first()
    )

    if not member:
        raise HTTPException(
            status_code=404,
            detail="Member tidak ditemukan"
        )

    if member.member_status != models.MemberStatus.PENDING:
        raise HTTPException(
            status_code=400,
            detail="Data pendaftar tidak ditemukan"
        )

    year = datetime.now().year
    gen_id = f"UB{year}-{member.id:03d}"

    temporary_password = password.generate_password(8)
    hashed_pw = security.hash_password(temporary_password)

    member.member_id = member.member_id or gen_id
    member.hashed_password = hashed_pw
    member.temporary_password = temporary_password
    member.must_change_password = True
    member.member_status = models.MemberStatus.ACTIVE
    member.approved_by = admin.admin_id
    member.approved_at = datetime.now()

    db.commit()
    db.refresh(member)

    return RedirectResponse(
        "/admin/dashboard",
        status_code=303
    )

@router.post("/members/{member_id}/delete", response_class=HTMLResponse)
def delete_member(
    member_id: int,
    db: Session = Depends(database.get_db),
    admin: models.Admin = Depends(verify_admin)
):
    # Cari anggota berdasarkan ID
    member = db.query(models.Member).filter(models.Member.id == member_id).first()

    # Jika anggota tidak ditemukan, lemparkan error 404
    if not member:
        raise HTTPException(status_code=404, detail="Anggota tidak ditemukan")

    member.member_status = models.MemberStatus.RESIGNED
    member.left_at = datetime.now()
    db.commit()

    # Redirect kembali ke halaman dashboard utama admin
    return RedirectResponse(
        url="/admin/dashboard?msg=deleted",
        status_code=303
    )

# ==========================================================
# RESET PASSWORD
# ==========================================================

@router.post("/members/{member_id}/reset-password", response_class=HTMLResponse)
def reset_password(
    member_id: int,
    db: Session = Depends(database.get_db),
    admin: models.Admin = Depends(verify_admin)
):
    member = db.query(models.Member).filter(models.Member.id == member_id).first()

    if not member:
        raise HTTPException(status_code=404, detail="Anggota tidak ditemukan")

    new_password = password.generate_password(8)

    member.hashed_password = security.hash_password(new_password)
    member.temporary_password = new_password
    member.must_change_password = True

    db.commit()

    return RedirectResponse(
        url=f"/admin/members/{member_id}",
        status_code=303
    )

# ==========================================================
# GENERATE PDF FORMULIR
# ==========================================================

@router.get("/member/{member_id}/preview")
async def preview_member_pdf(member_id: int, db: Session = Depends(database.get_db)):
    member = db.query(models.Member).filter(models.Member.id == member_id).first()
    if not member:
        raise HTTPException(status_code=404, detail="Anggota tidak ditemukan")
    try:
        pdf_bytes = generate_member_pdf(member)
    except Exception as e:
        logger.error("PDF gagal, member %s: %s", member_id, type(e).__name__)
        raise HTTPException(status_code=500, detail="PDF gagal dibuat")
    return Response(
        content=bytes(pdf_bytes),
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"inline; filename=Form_Pendaftaran_{member.id}.pdf"
        },
    )

# ==========================================================
# EDIT PROFILE ANGGOTA
# ==========================================================
@router.get("/members/{member_id}/edit-profile", response_class=HTMLResponse)
def change_profile_page(
    member_id: int,
    request: Request,
    db: Session = Depends(database.get_db),
    admin: models.Admin = Depends(verify_admin)
):
    member = (db.query(models.Member).filter(models.Member.id == member_id)).first()

    if not member:
        raise HTTPException(status_code=404, detail="Anggota tidak ditemukan")

    return templates.TemplateResponse(
        request=request,
        name="admin/change_profile.html",
        context={
            "request": request,
            "admin": admin,
            "member": member
        }
    )


@router.post("/members/{member_id}/edit-profile")
def edit_profile(
    member_id: int,
    request: Request,
    full_name: str = Form(...),
    birth_place: str = Form(...),
    birth_date: date = Form(...),
    gender: str = Form(...),
    address: str = Form(...),
    family_card_number: str = Form(...),
    identity_number: str = Form(...),
    phone_number: str = Form(...),
    spouse_name: str = Form(""),
    job: str = Form(...),
    dkm_group: str = Form(...),
    mandatory_savings: int = Form(...),
    member_status: str = Form(...),
    db: Session = Depends(database.get_db)
):
    member = (db.query(models.Member).filter(models.Member.id == member_id)).first()

    if not member:
        raise HTTPException(status_code=404, detail="Anggota tidak ditemukan")

    member.full_name = full_name
    member.birth_place = birth_place
    member.birth_date = birth_date
    member.gender = gender
    member.address = address
    member.family_card_number = family_card_number.strip() or None
    member.identity_number = identity_number.strip() or None
    member.phone_number = phone_number
    member.spouse_name = spouse_name
    member.job = job

    try:
        member.dkm_group = models.KelompokDKM(dkm_group)
        member.mandatory_savings = models.SetoranWajib(mandatory_savings)
        member.member_status = models.MemberStatus(member_status)
        db.commit()
    except (ValueError, IntegrityError):
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Data tidak valid atau NIK sudah dipakai"
        )

    return RedirectResponse(
        "/admin/dashboard",
        status_code=303
    )

# ==========================================================
# HALAMAN IMPORT
# ==========================================================

@router.get("/import", response_class=HTMLResponse)
async def import_members_page(
    request: Request,
    admin: models.Admin = Depends(verify_admin),
):
    return templates.TemplateResponse(
        request=request,
        name="admin/member_import.html",
        context={
            "admin": admin,
        }
    )


# ==========================================================
# PREVIEW + VALIDASI
# ==========================================================

@router.post("/import")
async def import_members(
    file: UploadFile = File(...),
    db: Session = Depends(database.get_db),
):
    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="File belum dipilih."
        )

    if not file.filename.lower().endswith(
        (".xlsx", ".xls")
    ):
        raise HTTPException(
            status_code=400,
            detail="File harus berupa Excel (.xlsx atau .xls)."
        )

    content = await file.read()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="File kosong."
        )

    result = _prepare_import_dataframe(
        content,
        db
    )

    return {
        "message": "File berhasil dibaca dan divalidasi.",
        "filename": file.filename,
        "total_data": result["total_data"],
        "valid_data": result["valid_data"],
        "invalid_data": result["invalid_data"],
        "new_data": result["new_data"],
        "duplicate_data": result["duplicate_data"],
        "preview": result["preview"],
        "valid_preview": result["valid_preview"],
        "invalid_preview": result["invalid_preview"],
        "duplicate_preview": result["duplicate_preview"],
    }


# ==========================================================
# CONFIRM IMPORT KE POSTGRESQL
# ==========================================================

@router.post("/import/confirm")
async def confirm_import(
    file: UploadFile = File(...),
    db: Session = Depends(database.get_db),
    admin: models.Admin = Depends(verify_admin),
):
    if not file.filename:
        raise HTTPException(status_code=400, detail="File belum dipilih.")

    if not file.filename.lower().endswith((".xlsx", ".xls")):
        raise HTTPException(status_code=400, detail="File harus berupa Excel (.xlsx atau .xls).")

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="File kosong.")

    result = _prepare_import_dataframe(content, db)
    df = result["df"]

    rows_to_import = df[
        (df["is_valid"]) & (df["import_status"] == "BARU")
    ]

    members_to_add = []
    try:
        for _, row in rows_to_import.iterrows():
            birth_date = None if pd.isna(row["birth_date"]) else row["birth_date"].date()
            submitted_at = None if pd.isna(row["submitted_at"]) else row["submitted_at"].to_pydatetime()
            left_at = None if pd.isna(row["left_at"]) else row["left_at"].to_pydatetime()
            approved_at = None if pd.isna(row["approved_at"]) else row["approved_at"].to_pydatetime()

            status_val = row["member_status"]
            if status_val is None or (isinstance(status_val, float) and pd.isna(status_val)):
                status_val = models.MemberStatus.PENDING

            member = models.Member(
                member_id=_clean_import_value(row["member_id"]),
                full_name=_clean_import_value(row["full_name"]),
                birth_date=birth_date,
                birth_place=_clean_import_value(row["birth_place"]),
                gender=_clean_import_value(row["gender"]),
                address=_clean_import_value(row["address"]),
                family_card_number=_clean_import_value(row["family_card_number"]),
                identity_number=_clean_import_value(row["identity_number"]),
                phone_number=_clean_import_value(row["phone_number"]),
                job=_clean_import_value(row["job"]),
                spouse_name=_clean_import_value(row["spouse_name"]),
                dkm_group=row["dkm_group"],
                mandatory_savings=_clean_import_value(row["mandatory_savings"]),
                submitted_at=submitted_at,
                approved_at=approved_at,
                approved_by=admin.admin_id if approved_at else None,
                member_status=status_val,
                left_at=left_at,
                status_note=_clean_import_value(row["status_note"]),
            )
            members_to_add.append(member)

        if members_to_add:
            db.add_all(members_to_add)
            db.commit()

        imported = len(members_to_add)
    except Exception as e:
        db.rollback()
        logger.error("Impor gagal: %s", type(e).__name__)
        raise HTTPException(
            status_code=400,
            detail="Impor gagal. Tidak ada data yang disimpan.",
        )

    return {
        "message": "Import data anggota berhasil.",
        "total_data": result["total_data"],
        "valid_data": result["valid_data"],
        "invalid_data": result["invalid_data"],
        "duplicate_data": result["duplicate_data"],
        "imported": imported,
        "skipped": result["total_data"] - imported,
    }
