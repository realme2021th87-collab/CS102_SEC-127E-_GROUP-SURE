"""clinic.py - ประวัติการรักษาและการจ่ายยา (เพิ่มได้อย่างเดียว แก้ไข/ลบไม่ได้)

ข้อมูลใช้โหมด append เท่านั้น และแต่ละรายการมี 'รหัสตรวจสอบ' (SHA-256)
ที่คำนวณต่อจากรายการก่อนหน้า ถ้ามีคนเปิดไฟล์ CSV มาแก้ โปรแกรมจะตรวจพบ
"""
import hashlib
from datetime import datetime
from storage import read_csv, append_csv

VISIT_FILE = "treatments.csv"
DRUG_FILE = "prescriptions.csv"
VISIT_COLUMNS = [
    "รหัสการรักษา", "วันเวลา", "อีเมลคนไข้", "ชื่อคนไข้", "อีเมลแพทย์", "ชื่อแพทย์",
    "อาการ", "คำวินิจฉัย", "คำแนะนำ", "รหัสตรวจสอบ",
]
DRUG_COLUMNS = [
    "รหัสการรักษา", "ชื่อยา", "สรรพคุณ", "วิธีใช้", "จำนวน", "คำเตือน",
]


def load_visits():
    return read_csv(VISIT_FILE, VISIT_COLUMNS)


def load_drugs():
    return read_csv(DRUG_FILE, DRUG_COLUMNS)


def get_drugs(visit_id, all_drugs):
    return [d for d in all_drugs if d["รหัสการรักษา"] == visit_id]


def make_checksum(visit, drugs, previous):
    """รหัสตรวจสอบ = SHA-256 ของ (รหัสก่อนหน้า + ข้อมูลการรักษา + รายการยา)"""
    parts = [previous]
    for col in VISIT_COLUMNS[:-1]:
        parts.append(visit[col])
    for drug in drugs:
        for col in DRUG_COLUMNS:
            parts.append(drug[col])
    return hashlib.sha256("\x1f".join(parts).encode()).hexdigest()


def find_tampered():
    """คืนรายการรหัสการรักษาที่ข้อมูลไม่ตรงกับรหัสตรวจสอบ"""
    all_drugs, previous, bad, known = load_drugs(), "", [], []
    for visit in load_visits():
        visit_id = visit["รหัสการรักษา"]
        drugs = get_drugs(visit_id, all_drugs)
        if make_checksum(visit, drugs, previous) != visit["รหัสตรวจสอบ"]:
            bad.append(visit_id)
        previous = visit["รหัสตรวจสอบ"]
        known.append(visit_id)
    for drug in all_drugs:
        if drug["รหัสการรักษา"] not in known + bad:
            bad.append(drug["รหัสการรักษา"])
    return bad


def one_line(text):
    """ตัดการขึ้นบรรทัดและช่องว่างเกิน ให้ตรงกับค่าที่อ่านกลับจาก CSV"""
    return " ".join(str(text).split())


def next_visit_id(visits, drugs):
    """เลขถัดไปจากเลขสูงสุดที่เคยใช้ในทั้งสองไฟล์"""
    highest = 0
    for row in visits + drugs:
        digits = row["รหัสการรักษา"][1:]
        if digits.isdecimal():
            highest = max(highest, int(digits))
    return "T" + str(highest + 1).zfill(4)


def save_visit(patient, doctor, symptom, diagnosis, advice, drugs, when=None):
    """บันทึกการรักษาและยาต่อท้ายไฟล์ เวลาถูกกำหนดโดยโปรแกรม คืนข้อมูลการรักษา"""
    visits = load_visits()
    visit = {
        "รหัสการรักษา": next_visit_id(visits, load_drugs()),
        "วันเวลา": (when or datetime.now()).strftime("%Y-%m-%d %H:%M:%S"),
        "อีเมลคนไข้": patient["อีเมล"], "ชื่อคนไข้": patient["ชื่อ"],
        "อีเมลแพทย์": doctor["อีเมล"], "ชื่อแพทย์": doctor["ชื่อ"],
        "อาการ": symptom, "คำวินิจฉัย": diagnosis, "คำแนะนำ": advice,
    }
    for col in visit:
        visit[col] = one_line(visit[col])
    rows = []
    for drug in drugs:
        row = {"รหัสการรักษา": visit["รหัสการรักษา"]}
        for col in DRUG_COLUMNS[1:]:
            row[col] = one_line(drug[col])
        rows.append(row)
    previous = visits[-1]["รหัสตรวจสอบ"] if visits else ""
    visit["รหัสตรวจสอบ"] = make_checksum(visit, rows, previous)
    append_csv(DRUG_FILE, DRUG_COLUMNS, rows)
    append_csv(VISIT_FILE, VISIT_COLUMNS, [visit])
    return visit


def get_history(email):
    """ประวัติของคนไข้คนเดียว เรียงจากล่าสุดไปเก่าสุด"""
    visits = [v for v in load_visits() if v["อีเมลคนไข้"] == email]

    def visit_time(visit):
        # เวลาเท่ากันให้เรียงต่อด้วยรหัสการรักษา
        return visit["วันเวลา"] + visit["รหัสการรักษา"]

    visits.sort(key=visit_time, reverse=True)
    return visits


def build_summary(visit, drugs, health_lines):
    """สร้างใบสรุปผลการรักษาและรายการยา"""
    line = "=" * 60
    lines = [
        line, "ใบสรุปผลการรักษาและรายการยา", line,
        "เลขที่: " + visit["รหัสการรักษา"] + "    วันเวลา: " + visit["วันเวลา"],
        "คนไข้: " + visit["ชื่อคนไข้"], "แพทย์ผู้ตรวจ: " + visit["ชื่อแพทย์"],
    ]
    lines += health_lines
    lines += [
        "-" * 60, "อาการที่มาพบแพทย์: " + visit["อาการ"],
        "คำวินิจฉัย: " + visit["คำวินิจฉัย"], "คำแนะนำ: " + visit["คำแนะนำ"],
        "-" * 60, "รายการยา",
    ]
    if not drugs:
        lines.append("  (ไม่มีการจ่ายยา)")
    for i, drug in enumerate(drugs, start=1):
        lines.append(str(i) + ". " + drug["ชื่อยา"] + "  จำนวน: " + drug["จำนวน"])
        lines.append("    สรรพคุณ: " + drug["สรรพคุณ"])
        lines.append("    วิธีใช้: " + drug["วิธีใช้"])
        lines.append("    คำเตือน: " + drug["คำเตือน"])
    lines += [line, "เอกสารจากโครงงานการศึกษา ไม่ใช่ใบสั่งยาจริง"]
    return "\n".join(lines)
