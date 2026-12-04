"""notifications.py - การแจ้งเตือนของคนไข้ (คำนวณใหม่ทุกครั้งจากข้อมูลจริง)

ไม่เก็บตัวแจ้งเตือนลงไฟล์ เก็บเฉพาะว่าอ่านรายการใดแล้ว จึงอัปเดตตามข้อมูลเสมอ
"""
from datetime import datetime

from account import ALLERGY, get_health_names
from inventory import CABINET_FILE, SHOPPING_FILE, WARN_DAYS, days_left, expiry_status, load_items
from medicine import find_by_name, match_allergies
from orders import get_items, get_order_history, load_order_items
from storage import append_csv, read_csv, safe_int

READ_FILE = "notification_reads.csv"
READ_COLUMNS = ["อีเมล", "รหัสแจ้งเตือน", "วันเวลา"]
MAX_ORDERS = 10
# (ชนิด, ข้อความหัวข้อ, ระดับ, หน้าที่เกี่ยวข้อง)
TYPES = (
    ("allergy", "ยาตรงกับประวัติแพ้ยา", "danger", "รายการยา"),
    ("expired", "ยาหมดอายุแล้ว ห้ามใช้", "danger", "กล่องยา"),
    ("soon", "ยาใกล้หมดอายุ", "warn", "กล่องยา"),
    ("empty", "ยาหมด ควรซื้อเพิ่ม", "warn", "กล่องยา"),
    ("cancel", "ยกเลิกคำสั่งซื้อแล้ว", "info", "ประวัติการสั่งซื้อยา"),
    ("order", "สั่งซื้อยาสำเร็จ", "info", "ประวัติการสั่งซื้อยา"),
)


def make_notification(kind, key, name, detail, time=""):
    """สร้างการแจ้งเตือน 1 รายการ key ใช้จำว่าอ่านแล้วหรือยัง"""
    for type_kind, title, level, page in TYPES:
        if type_kind == kind:
            return {
                "id": kind + "|" + key, "kind": kind, "title": title, "level": level,
                "page": page, "name": name, "detail": detail, "time": time,
            }
    raise ValueError("ไม่รู้จักชนิดการแจ้งเตือน: " + kind)


def cabinet_notifications(cabinet):
    """แจ้งยาหมดอายุ ใกล้หมดอายุ และของหมด จากกล่องยา"""
    result = []
    for item in cabinet:
        name, expiry = item["ชื่อยา"], item["วันหมดอายุ"]
        days = days_left(expiry)
        if days is not None and days < 0:
            result.append(make_notification("expired", name + "|" + expiry, name, expiry_status(expiry)))
        elif days is not None and days <= WARN_DAYS:
            result.append(make_notification("soon", name + "|" + expiry, name, expiry_status(expiry)))
        if safe_int(item["จำนวน"]) <= 0:
            result.append(make_notification("empty", name, name, "จำนวนคงเหลือ 0"))
    return result


def allergy_notifications(email, items, medicines):
    """แจ้งยาในกล่องยาหรือรายการซื้อที่ตรงกับประวัติแพ้ยา"""
    allergies, result, seen = get_health_names(email, ALLERGY), [], []
    for item in items:
        med = find_by_name(medicines, item["ชื่อยา"])
        if med is None or item["ชื่อยา"] in seen:
            continue
        seen.append(item["ชื่อยา"])
        found = match_allergies(med, allergies)
        if found:
            result.append(make_notification(
                "allergy", item["ชื่อยา"] + "|" + ",".join(found), item["ชื่อยา"],
                "แพ้ยา: " + ", ".join(found),
            ))
    return result


def order_notifications(email):
    """แจ้งคำสั่งซื้อและการยกเลิกล่าสุด"""
    result, all_items = [], load_order_items()
    for order in get_order_history(email)[:MAX_ORDERS]:
        order_id = order["รหัสคำสั่งซื้อ"]
        detail = str(len(get_items(order_id, all_items))) + " รายการ"
        result.append(make_notification("order", order_id, order_id, detail, order["วันเวลา"]))
        if order["เวลายกเลิก"]:
            result.append(make_notification("cancel", order_id, order_id, detail, order["เวลายกเลิก"]))

    def event_time(notice):
        # เวลาเท่ากัน ให้การยกเลิกอยู่ก่อนการสั่งซื้อ (ใหม่กว่า)
        return notice["time"] + ("1" if notice["kind"] == "cancel" else "0")

    result.sort(key=event_time, reverse=True)
    return result


def build_notifications(email, medicines):
    """รวมการแจ้งเตือนทั้งหมดของบัญชีนี้ เรียงอันตราย > เตือน > ทั่วไป (ล่าสุดก่อน)"""
    cabinet = load_items(CABINET_FILE, email)
    shopping = load_items(SHOPPING_FILE, email)
    result = allergy_notifications(email, cabinet + shopping, medicines)
    result += cabinet_notifications(cabinet)
    result += order_notifications(email)

    def level_order(notice):
        return ("danger", "warn", "info").index(notice["level"])

    result.sort(key=level_order)
    reads = load_reads(email)
    for notice in result:
        notice["read"] = notice["id"] in reads
    return result


def load_reads(email):
    """รหัสแจ้งเตือนที่บัญชีนี้อ่านแล้ว"""
    rows = read_csv(READ_FILE, READ_COLUMNS)
    return [r["รหัสแจ้งเตือน"] for r in rows if r["อีเมล"] == email]


def count_unread(notices):
    return sum(1 for n in notices if not n["read"])


def mark_read(email, notices):
    """บันทึกว่าอ่านแล้ว เฉพาะรายการที่ยังไม่อ่าน คืนจำนวนที่บันทึก"""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    rows = [
        {"อีเมล": email, "รหัสแจ้งเตือน": n["id"], "วันเวลา": now}
        for n in notices if not n["read"]
    ]
    if rows:
        append_csv(READ_FILE, READ_COLUMNS, rows)
    return len(rows)
