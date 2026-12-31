from io import BytesIO
from fastapi import HTTPException
import pandas as pd

from app.models.member import (
    KelompokDKM,
    Member,
    MemberStatus,
    SetoranWajib,
)
from app.services.import_parsers import parse_date

# ==========================================================
# KONFIGURASI IMPORT
# ==========================================================

IMPORT_COLUMN_MAPPING = {
    "NOMOR ANGGOTA": "member_id",
    "NAMA": "full_name",
    "TANGGAL LAHIR": "birth_date",
    "TEMPAT LAHIR": "birth_place",
    "JENIS KELAMIN": "gender",
    "ALAMAT": "address",
    "NOMOR KARTU KELUARGA": "family_card_number",
    "NOMOR KTP": "identity_number",
    "NO TLP / HP": "phone_number",
    "PEKERJAAN": "job",
    "NAMA SUAMI / ISTRI": "spouse_name",
    "KELOMPOK DKM": "dkm_group",
    "SIMPANAN WAJIB": "mandatory_savings",
    "TANGGAL MASUK KOPERASI": "submitted_at",
    "AKTIF / KELUAR": "member_status",
    "TANGGAL KELUAR": "left_at",
    "KETERANGAN": "status_note",
}

IMPORT_PREVIEW_COLUMNS = [
    "member_id",
    "full_name",
    "birth_date",
    "birth_place",
    "gender",
    "address",
    "family_card_number",
    "identity_number",
    "phone_number",
    "job",
    "spouse_name",
    "dkm_group",
    "mandatory_savings",
    "submitted_at",
    "approved_at",
    "member_status",
    "left_at",
    "status_note",
    "import_status",
    "errors",
]

GENDER_MAPPING = {
    "L": "Pria",
    "LAKI-LAKI": "Pria",
    "LAKI LAKI": "Pria",
    "PRIA": "Pria",
    "P": "Wanita",
    "PEREMPUAN": "Wanita",
    "WANITA": "Wanita",
}

STATUS_MAPPING = {
    "AKTIF": MemberStatus.ACTIVE,
    "TIDAK AKTIF": MemberStatus.INACTIVE,
    "KELUAR": MemberStatus.RESIGNED,
}

DKM_MAPPING = {
    item.value.strip().upper(): item
    for item in KelompokDKM
}

SAVINGS_MAPPING = {
    "25K": SetoranWajib.LEVEL_25K,
    "50K": SetoranWajib.LEVEL_50K,
    "100K": SetoranWajib.LEVEL_100K,
    "250K": SetoranWajib.LEVEL_250K,
    "500K": SetoranWajib.LEVEL_500K,
}


# ==========================================================
# HELPER
# ==========================================================

def _clean_text(value):
    """Mengubah nilai kosong/NaN menjadi string kosong."""
    if pd.isna(value):
        return ""

    return str(value).strip()


def _add_import_error(df, mask, message):
    """Menambahkan pesan error tanpa menghapus error sebelumnya."""
    if not mask.any():
        return

    df.loc[mask, "is_valid"] = False

    df.loc[mask, "errors"] = df.loc[mask, "errors"].apply(
        lambda current:
            f"{current}; {message}"
            if current
            else message
    )


def _parse_optional_date(df, column, label):
    parsed, invalid = [], []
    for value in df[column]:
        try:
            parsed.append(parse_date(value))
            invalid.append(False)
        except ValueError:
            parsed.append(None)
            invalid.append(True)
    df[column] = pd.to_datetime(pd.Series(parsed, index=df.index))
    _add_import_error(df, pd.Series(invalid, index=df.index), f"{label} tidak valid")


def _normalize_savings(value):
    """
    Simpanan wajib boleh kosong.
    Jika diisi, harus bisa dikenali sebagai enum SetoranWajib.
    """
    # Cell Excel kosong pada kolom numerik biasanya dibaca pandas sebagai NaN.
    # NaN harus dianggap sama dengan kosong, bukan sebagai nilai invalid.
    if value is None or pd.isna(value):
        return None

    if str(value).strip() == "":
        return None

    # Nilai dari Excel sering terbaca sebagai angka.
    try:
        numeric_value = int(float(value))

        try:
            return SetoranWajib(numeric_value)
        except ValueError:
            pass

    except (ValueError, TypeError):
        pass

    normalized = str(value).upper().strip()

    return SAVINGS_MAPPING.get(normalized)


def _optional_value(value):
    """Mengubah NaN/NaT menjadi None untuk SQLAlchemy."""
    if value is None or pd.isna(value):
        return None
    return value


def _clean_import_value(value):
    if value is None:
        return None

    if isinstance(value, str):
        value = value.strip()
        return value if value else None

    try:
        if pd.isna(value):
            return None
    except (TypeError, ValueError):
        pass

    return value


def _prepare_import_dataframe(content, db):
    """
    Satu-satunya fungsi yang melakukan:
    Excel -> cleaning -> normalisasi -> validasi -> duplicate -> statistik.

    Endpoint preview dan confirm sama-sama menggunakan fungsi ini.
    """

    # ------------------------------------------------------
    # 1. Baca Excel
    # ------------------------------------------------------

    try:
        df = pd.read_excel(
            BytesIO(content),
            header=1,
            dtype=object,
        )
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"File Excel tidak dapat dibaca: {str(e)}"
        )

    # Buang baris yang benar-benar kosong.
    df = df.dropna(how="all").copy()

    if df.empty:
        raise HTTPException(
            status_code=400,
            detail="File Excel tidak memiliki data."
        )

    # ------------------------------------------------------
    # 2. Bersihkan nama kolom
    # ------------------------------------------------------

    df.columns = (
        df.columns
        .astype(str)
        .str.strip()
    )

    missing_columns = [
        column
        for column in IMPORT_COLUMN_MAPPING
        if column not in df.columns
    ]

    if missing_columns:
        raise HTTPException(
            status_code=400,
            detail={
                "message": "Kolom Excel tidak lengkap.",
                "missing_columns": missing_columns,
            }
        )

    # Hanya ambil kolom yang memang dipakai aplikasi.
    df = df[
        list(IMPORT_COLUMN_MAPPING.keys())
    ].copy()

    df.rename(
        columns=IMPORT_COLUMN_MAPPING,
        inplace=True,
    )

    # ------------------------------------------------------
    # 3. Cleaning
    # ------------------------------------------------------

    # Harus dicek sebelum semua nilai diubah menjadi teks.
    numeric_id = pd.Series(False, index=df.index)
    for column in ["identity_number", "family_card_number"]:
        numeric_id |= df[column].map(
            lambda v: isinstance(v, (int, float)) and not pd.isna(v))

    date_columns = ["birth_date", "submitted_at", "left_at"]
    for column in df.columns:
        if column not in date_columns:
            df[column] = df[column].fillna("").astype(str).str.strip()

    # ------------------------------------------------------
    # 4. Validasi dasar
    #
    # HANYA NAMA YANG WAJIB.
    #
    # Field lain boleh kosong.
    # Kalau diisi, harus valid.
    # ------------------------------------------------------

    df["is_valid"] = True
    df["errors"] = ""

    _add_import_error(df, numeric_id, "NIK/KK harus berformat Teks di Excel")

    empty_name = (
        df["full_name"].isna()
        | df["full_name"].astype(str).str.strip().eq("")
    )

    _add_import_error(
        df,
        empty_name,
        "Nama kosong"
    )

    # ------------------------------------------------------
    # 5. Gender
    # ------------------------------------------------------

    raw_gender = df["gender"].astype(str).str.strip()

    df["gender"] = (
        raw_gender
        .str.upper()
        .map(GENDER_MAPPING)
    )

    invalid_gender = df["gender"].isna()

    _add_import_error(
        df,
        invalid_gender,
        "Jenis kelamin tidak valid"
    )

    # ------------------------------------------------------
    # 6. Kelompok DKM
    # ------------------------------------------------------

    raw_dkm = df["dkm_group"].astype(str).str.strip()

    df["dkm_group"] = (
        raw_dkm
        .str.upper()
        .map(DKM_MAPPING)
    )

    invalid_dkm = df["dkm_group"].isna()

    _add_import_error(
        df,
        invalid_dkm,
        "Kelompok DKM tidak valid"
    )

    # ------------------------------------------------------
    # 7. Simpanan wajib
    # ------------------------------------------------------

    raw_savings = df["mandatory_savings"].copy()

    df["mandatory_savings"] = (
        raw_savings.apply(_normalize_savings)
    )

    invalid_savings = (
        raw_savings.astype(str).str.strip().ne("")
        & df["mandatory_savings"].isna()
    )

    _add_import_error(
        df,
        invalid_savings,
        "Simpanan wajib tidak valid"
    )

    # ------------------------------------------------------
    # 8. Status anggota
    # ------------------------------------------------------

    raw_status = df["member_status"].astype(str).str.strip()
    non_empty_status = raw_status.ne("")

    df["member_status"] = (
        raw_status
        .str.upper()
        .map(STATUS_MAPPING)
    )

    invalid_status = (
        non_empty_status
        & df["member_status"].isna()
    )

    _add_import_error(
        df,
        invalid_status,
        "Status anggota tidak valid"
    )

    # ------------------------------------------------------
    # 9. Tanggal
    # ------------------------------------------------------

    _parse_optional_date(
        df,
        "birth_date",
        "Tanggal lahir"
    )

    _parse_optional_date(
        df,
        "submitted_at",
        "Tanggal masuk koperasi"
    )

    _parse_optional_date(
        df,
        "left_at",
        "Tanggal keluar"
    )

    # Tanggal approved mengikuti tanggal masuk koperasi.
    df["approved_at"] = df["submitted_at"]

    # ------------------------------------------------------
    # 10. Normalisasi member_id dan KTP
    # ------------------------------------------------------

    for column in [
        "member_id",
        "identity_number",
    ]:
        df[column] = (
            df[column]
            .fillna("")
            .astype(str)
            .str.strip()
            .replace({
                "nan": "",
                "NaN": "",
                "NAN": "",
            })
        )

    # ------------------------------------------------------
    # 11. Duplicate dalam Excel
    # ------------------------------------------------------

    duplicate_member_excel = (
        df["member_id"].ne("")
        & df["member_id"].duplicated(keep=False)
    )

    _add_import_error(
        df,
        duplicate_member_excel,
        "Nomor anggota duplikat dalam Excel"
    )

    duplicate_identity_excel = (
        df["identity_number"].ne("")
        & df["identity_number"].duplicated(keep=False)
    )

    _add_import_error(
        df,
        duplicate_identity_excel,
        "Nomor KTP duplikat dalam Excel"
    )

    # ------------------------------------------------------
    # 12. Duplicate dengan database
    # ------------------------------------------------------

    member_ids = (
        df.loc[
            df["member_id"].ne(""),
            "member_id"
        ]
        .unique()
        .tolist()
    )

    identity_numbers = (
        df.loc[
            df["identity_number"].ne(""),
            "identity_number"
        ]
        .unique()
        .tolist()
    )

    existing_member_ids = set()

    if member_ids:
        existing_member_ids = {
            value
            for value, in (
                db.query(Member.member_id)
                .filter(Member.member_id.in_(member_ids))
                .all()
            )
            if value
        }

    existing_identity_numbers = set()

    if identity_numbers:
        existing_identity_numbers = {
            value
            for value, in (
                db.query(Member.identity_number)
                .filter(
                    Member.identity_number.in_(identity_numbers)
                )
                .all()
            )
            if value
        }

    duplicate_member_database = (
        df["member_id"].isin(existing_member_ids)
    )

    _add_import_error(
        df,
        duplicate_member_database,
        "Nomor anggota sudah ada di database"
    )

    duplicate_identity_database = (
        df["identity_number"].isin(
            existing_identity_numbers
        )
    )

    _add_import_error(
        df,
        duplicate_identity_database,
        "Nomor KTP sudah ada di database"
    )

    # ------------------------------------------------------
    # 13. Status import
    # ------------------------------------------------------

    df["import_status"] = "BARU"

    # Invalid selalu tidak boleh diimport.
    df.loc[
        ~df["is_valid"],
        "import_status"
    ] = "INVALID"

    # Duplicate hanya untuk data yang valid.
    # Jika sebuah baris sekaligus invalid dan duplicate, status INVALID
    # tetap diprioritaskan agar tabel tidak tumpang tindih.
    duplicate_mask = (
        duplicate_member_excel
        | duplicate_identity_excel
        | duplicate_member_database
        | duplicate_identity_database
    )

    df.loc[
        duplicate_mask & df["is_valid"],
        "import_status"
    ] = "DUPLIKAT"

    # ------------------------------------------------------
    # 14. Statistik
    # ------------------------------------------------------

    total_data = len(df)

    invalid_data = int(
        (~df["is_valid"]).sum()
    )

    duplicate_data = int(
        (df["import_status"] == "DUPLIKAT").sum()
    )

    new_data = int(
        (
            (df["is_valid"])
            & (df["import_status"] == "BARU")
        ).sum()
    )

    # Data valid berarti valid dan tidak duplicate.
    valid_data = new_data

    # ------------------------------------------------------
    # 15. Siapkan preview
    # ------------------------------------------------------

    preview_df = df[IMPORT_PREVIEW_COLUMNS].copy()

    # Enum -> value untuk JSON.
    for column in [
        "dkm_group",
        "mandatory_savings",
        "member_status",
    ]:
        preview_df[column] = preview_df[column].apply(
            lambda value:
                value.value
                if hasattr(value, "value")
                else (
                    "" if pd.isna(value)
                    else value
                )
        )

    # Timestamp/date -> string.
    for column in [
        "birth_date",
        "submitted_at",
        "approved_at",
        "left_at",
    ]:
        preview_df[column] = preview_df[column].apply(
            lambda value:
                value.strftime("%Y-%m-%d")
                if pd.notna(value)
                else ""
        )

    # NaN/NA -> string kosong.
    preview_df = preview_df.fillna("")

    # Pisahkan preview menjadi 3 tabel agar data valid, invalid,
    # dan duplikat tidak bercampur.
    valid_preview = preview_df[
        preview_df["import_status"] == "BARU"
    ].head(20).to_dict(orient="records")

    invalid_preview = preview_df[
        preview_df["import_status"] == "INVALID"
    ].head(20).to_dict(orient="records")

    duplicate_preview = preview_df[
        preview_df["import_status"] == "DUPLIKAT"
    ].head(20).to_dict(orient="records")

    return {
        "df": df,
        "total_data": total_data,
        "valid_data": valid_data,
        "invalid_data": invalid_data,
        "new_data": new_data,
        "duplicate_data": duplicate_data,
        "preview": valid_preview + invalid_preview + duplicate_preview,
        "valid_preview": valid_preview,
        "invalid_preview": invalid_preview,
        "duplicate_preview": duplicate_preview,
    }
