from io import BytesIO
import pandas as pd


def build_members_excel(members) -> BytesIO:
    data = []
    for idx, member in enumerate(members, start=1):
        data.append({
            "NO": idx,
            "NOMOR ANGGOTA": member.member_id or "",
            "NAMA": member.full_name or "",
            "TEMPAT LAHIR": member.birth_place or "",
            "TANGGAL LAHIR": member.birth_date.strftime("%Y-%m-%d") if member.birth_date else "",
            "JENIS KELAMIN": member.gender or "",
            "ALAMAT": member.address or "",
            "NOMOR KARTU KELUARGA": member.family_card_number or "",
            "NOMOR KTP": member.identity_number or "",
            "NO TLP / HP": member.phone_number or "",
            "NAMA SUAMI / ISTRI": member.spouse_name or "",
            "PEKERJAAN": member.job or "",
            "KELOMPOK DKM": member.dkm_group.value if hasattr(member.dkm_group, "value") else (member.dkm_group or ""),
            "SIMPANAN WAJIB": member.mandatory_savings.value if hasattr(member.mandatory_savings, "value") else (member.mandatory_savings or ""),
            "TANGGAL MASUK KOPERASI": member.submitted_at.strftime("%Y-%m-%d %H:%M:%S") if member.submitted_at else "",
            "TANGGAL DISETUJUI": member.approved_at.strftime("%Y-%m-%d %H:%M:%S") if member.approved_at else "",
            "DISETUJUI OLEH": member.approved_by or "",
            "STATUS ANGGOTA": member.member_status.value if hasattr(member.member_status, "value") else (member.member_status or ""),
            "TANGGAL KELUAR": member.left_at.strftime("%Y-%m-%d %H:%M:%S") if member.left_at else "",
            "CATATAN STATUS": member.status_note or "",
        })

    df = pd.DataFrame(data)

    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Data Member")
        for row in writer.sheets["Data Member"].iter_rows():
            for cell in row:
                if cell.data_type == "f":
                    cell.data_type = "s"

    output.seek(0)
    return output
