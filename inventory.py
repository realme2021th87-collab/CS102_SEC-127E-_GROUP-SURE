"""inventory.py - กล่องยาในบ้าน และรายการยาที่ต้องการจะซื้อ (แยกตามบัญชี)"""
from datetime import date, datetime
from helpers import parse_date
from medicine import NAME, INGREDIENT, WARNING, find_by_name
from storage import read_csv, write_csv, safe_int

CABINET_FILE = "cabinet.csv"
SHOPPING_FILE = "shopping.csv"
CABINET_COLUMNS = ["อีเมล", "ชื่อยา", "จำนวน", "วันหมดอายุ", "รูปภาพ", "หมายเหตุ"]
SHOPPING_COLUMNS = ["อีเมล", "ชื่อยา", "จำนวน", "หมายเหตุ"]
WARN_DAYS = 30


def get_columns(filename):
    if filename == CABINET_FILE:
        return CABINET_COLUMNS
    return SHOPPING_COLUMNS


def load_items(filename, email):
    """อ่านรายการของผู้ใช้คนนี้เท่านั้น"""
    rows = read_csv(filename, get_columns(filename))
    return [r for r in rows if r["อีเมล"] == email]


def save_item(filename, email, name, qty, increment=False, **extra):
    """เพิ่มหรืออัปเดตรายการ increment=True คือบวกเพิ่มจากจำนวนเดิม
    extra คือคอลัมน์อื่น ค่าว่างหมายถึงคงค่าเดิมไว้ คืนจำนวนล่าสุด"""
    columns = get_columns(filename)
    rows = read_csv(filename, columns)
    target = None
    for row in rows:
        if row["อีเมล"] == email and row["ชื่อยา"] == name:
            target = row
    if target is None:
        target = {col: "" for col in columns}
        target["อีเมล"], target["ชื่อยา"] = email, name
        rows.append(target)
    if increment:
        qty += safe_int(target["จำนวน"])
    target["จำนวน"] = str(qty)
    for col, value in extra.items():
        if value != "":
            target[col] = value
    write_csv(filename, columns, rows)
    return qty


def remove_item(filename, email, name):
    """ลบรายการ คืน True ถ้าพบและลบแล้ว"""
    columns = get_columns(filename)
    rows = read_csv(filename, columns)
    kept = [r for r in rows if not (r["อีเมล"] == email and r["ชื่อยา"] == name)]
    if len(kept) == len(rows):
        return False
    write_csv(filename, columns, kept)
    return True


def clear_items(filename, email):
    columns = get_columns(filename)
    rows = read_csv(filename, columns)
    write_csv(filename, columns, [r for r in rows if r["อีเมล"] != email])


def days_left(expiry_text):
    """จำนวนวันก่อนหมดอายุ (ติดลบ = หมดแล้ว) ถ้าไม่มีวันที่คืน None"""
    try:
        return (parse_date(expiry_text) - date.today()).days
    except ValueError:
        return None


def expiry_status(expiry_text):
    days = days_left(expiry_text)
    if days is None:
        return "ไม่ระบุวันหมดอายุ"
    if days < 0:
        return "หมดอายุแล้ว " + str(-days) + " วัน"
    if days <= WARN_DAYS:
        return "ใกล้หมดอายุ เหลือ " + str(days) + " วัน"
    return "ปกติ เหลือ " + str(days) + " วัน"


def audit_cabinet(medicines, items):
    """ตรวจกล่องยา คืน dict ของยาหมดอายุ ใกล้หมดอายุ ของหมด และยาที่ยังไม่มี"""
    expired, soon, empty = [], [], []
    for item in items:
        days = days_left(item["วันหมดอายุ"])
        if days is not None and days < 0:
            expired.append(item["ชื่อยา"])
        elif days is not None and days <= WARN_DAYS:
            soon.append(item["ชื่อยา"])
        if safe_int(item["จำนวน"]) <= 0:
            empty.append(item["ชื่อยา"])
    owned = [item["ชื่อยา"] for item in items]
    missing = [m for m in medicines if m[NAME] not in owned]
    return {"expired": expired, "soon": soon, "empty": empty, "missing": missing}


def build_pharmacy_sheet(medicines, items, title, symptoms, health_note):
    """สร้างข้อความใบยื่นร้านขายยา"""
    line = "=" * 60
    lines = [line, title, "วันที่ออกรายการ: " + datetime.now().strftime("%Y-%m-%d %H:%M"), line]
    lines.append("อาการ / ผู้ใช้งาน: " + (symptoms or "-"))
    lines.append("ประวัติแพ้ยา / โรคประจำตัว: " + (health_note or "-"))
    lines.append("-" * 60)
    if not items:
        lines.append("(ยังไม่มีรายการยา)")
    for i, item in enumerate(items, start=1):
        med = find_by_name(medicines, item["ชื่อยา"]) or {}
        lines.append(str(i) + ". [ ] " + item["ชื่อยา"] + "  จำนวน: " + item["จำนวน"])
        lines.append("    สารสำคัญ: " + med.get(INGREDIENT, "-"))
        lines.append("    สรรพคุณ: " + med.get("สรรพคุณ", "-"))
        lines.append("    ข้อควรระวัง: " + med.get(WARNING, "-"))
        if item["หมายเหตุ"]:
            lines.append("    หมายเหตุ: " + item["หมายเหตุ"])
    lines.append(line)
    lines.append("กรุณาให้เภสัชกรตรวจสอบข้อบ่งใช้ ขนาดยา และข้อห้ามก่อนจ่ายยา")
    return "\n".join(lines)
