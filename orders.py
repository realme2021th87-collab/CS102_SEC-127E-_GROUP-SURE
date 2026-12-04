"""orders.py - ประวัติการสั่งซื้อยา (เพิ่มได้อย่างเดียว แก้ไข/ลบไม่ได้)

เมื่อกดสั่งซื้อ รายการซื้อทั้งหมดย้ายมาเก็บที่นี่ ใช้หลักเดียวกับ clinic.py คือ
append อย่างเดียว เวลาถูกกำหนดโดยโปรแกรม และมีรหัสตรวจสอบ SHA-256
การยกเลิกก็เพิ่มเป็นแถวใหม่ใน order_cancels.csv โดยไม่แก้คำสั่งซื้อเดิม
สถานะ 'สำเร็จ' หมายถึงบันทึกคำสั่งซื้อแล้ว ไม่ได้หมายถึงร้านขายยาขายแล้ว
"""
import hashlib
from datetime import datetime

from clinic import one_line
from inventory import SHOPPING_FILE, clear_items, load_items
from medicine import INGREDIENT, WARNING, find_by_name
from storage import append_csv, read_csv, safe_int

ORDER_FILE = "orders.csv"
ORDER_ITEM_FILE = "order_items.csv"
CANCEL_FILE = "order_cancels.csv"
ORDER_COLUMNS = [
    "รหัสคำสั่งซื้อ", "วันเวลา", "อีเมล", "ชื่อผู้สั่ง", "หัวข้อ", "อาการ",
    "ข้อมูลสุขภาพ", "ช่องทาง", "สถานะ", "รหัสตรวจสอบ",
]
ORDER_ITEM_COLUMNS = [
    "รหัสคำสั่งซื้อ", "ชื่อยา", "จำนวน", "สารสำคัญ", "สรรพคุณ", "ข้อควรระวัง", "หมายเหตุ",
]
CANCEL_COLUMNS = ["รหัสคำสั่งซื้อ", "วันเวลา", "อีเมล", "รหัสตรวจสอบ"]
CHANNELS = ("แอป", "Console")
SUCCESS, CANCELLED = "สำเร็จ", "ยกเลิกแล้ว"


def load_orders():
    return read_csv(ORDER_FILE, ORDER_COLUMNS)


def load_order_items():
    return read_csv(ORDER_ITEM_FILE, ORDER_ITEM_COLUMNS)


def load_cancels():
    return read_csv(CANCEL_FILE, CANCEL_COLUMNS)


def get_items(order_id, all_items):
    return [i for i in all_items if i["รหัสคำสั่งซื้อ"] == order_id]


def make_checksum(order, items, previous):
    """รหัสตรวจสอบ = SHA-256 ของ (รหัสก่อนหน้า + คำสั่งซื้อ + รายการยา)"""
    parts = [previous]
    for col in ORDER_COLUMNS[:-1]:
        parts.append(order[col])
    for item in items:
        for col in ORDER_ITEM_COLUMNS:
            parts.append(item[col])
    return hashlib.sha256("\x1f".join(parts).encode()).hexdigest()


def make_cancel_checksum(cancel, previous):
    parts = [previous] + [cancel[col] for col in CANCEL_COLUMNS[:-1]]
    return hashlib.sha256("\x1f".join(parts).encode()).hexdigest()


def find_tampered_orders():
    """คืนรหัสคำสั่งซื้อที่ข้อมูล (หรือการยกเลิก) ไม่ตรงกับรหัสตรวจสอบ"""
    all_items, previous, bad = load_order_items(), "", []
    for order in load_orders():
        items = get_items(order["รหัสคำสั่งซื้อ"], all_items)
        if make_checksum(order, items, previous) != order["รหัสตรวจสอบ"]:
            bad.append(order["รหัสคำสั่งซื้อ"])
        previous = order["รหัสตรวจสอบ"]
    previous = ""
    for cancel in load_cancels():
        if make_cancel_checksum(cancel, previous) != cancel["รหัสตรวจสอบ"]:
            bad.append(cancel["รหัสคำสั่งซื้อ"])
        previous = cancel["รหัสตรวจสอบ"]
    return bad


def next_order_id(orders, items):
    """เลขถัดไปจากเลขสูงสุดที่เคยใช้ในทั้งสองไฟล์"""
    highest = 0
    for row in orders + items:
        digits = row["รหัสคำสั่งซื้อ"][1:]
        if digits.isdecimal():
            highest = max(highest, int(digits))
    return "O" + str(highest + 1).zfill(4)


def make_items(shopping, medicines):
    """คัดลอกข้อมูลยา ณ เวลาสั่งซื้อ เพื่อไม่ให้เปลี่ยนตามคลังยาในภายหลัง"""
    rows = []
    for item in shopping:
        med = find_by_name(medicines, item["ชื่อยา"]) or {}
        rows.append({
            "ชื่อยา": one_line(item["ชื่อยา"]), "จำนวน": one_line(item["จำนวน"]),
            "สารสำคัญ": one_line(med.get(INGREDIENT, "-")),
            "สรรพคุณ": one_line(med.get("สรรพคุณ", "-")),
            "ข้อควรระวัง": one_line(med.get(WARNING, "-")),
            "หมายเหตุ": one_line(item["หมายเหตุ"]),
        })
    return rows


def place_order(user, medicines, title, symptoms, health, channel):
    """ย้ายรายการซื้อทั้งหมดของผู้ใช้ไปเป็นคำสั่งซื้อ แล้วล้างรายการซื้อ คืนคำสั่งซื้อ"""
    shopping = load_items(SHOPPING_FILE, user["อีเมล"])
    if not shopping:
        raise ValueError("ยังไม่มีรายการยา กรุณาเพิ่มก่อน")
    if channel not in CHANNELS:
        raise ValueError("ช่องทางไม่ถูกต้อง")
    orders = load_orders()
    order = {
        "รหัสคำสั่งซื้อ": next_order_id(orders, load_order_items()),
        "วันเวลา": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "อีเมล": user["อีเมล"], "ชื่อผู้สั่ง": user["ชื่อ"], "หัวข้อ": title,
        "อาการ": symptoms, "ข้อมูลสุขภาพ": health, "ช่องทาง": channel, "สถานะ": SUCCESS,
    }
    for col in order:
        order[col] = one_line(order[col])
    items = make_items(shopping, medicines)
    for item in items:
        item["รหัสคำสั่งซื้อ"] = order["รหัสคำสั่งซื้อ"]
    previous = orders[-1]["รหัสตรวจสอบ"] if orders else ""
    order["รหัสตรวจสอบ"] = make_checksum(order, items, previous)
    append_csv(ORDER_ITEM_FILE, ORDER_ITEM_COLUMNS, items)
    append_csv(ORDER_FILE, ORDER_COLUMNS, [order])
    # ล้างหลังบันทึกสำเร็จเท่านั้น รายการซื้อจึงไม่หายถ้าบันทึกไม่ได้
    clear_items(SHOPPING_FILE, user["อีเมล"])
    return order


def get_cancel_times():
    """คืน dict ของ รหัสคำสั่งซื้อ -> เวลาที่ยกเลิก"""
    return {c["รหัสคำสั่งซื้อ"]: c["วันเวลา"] for c in load_cancels()}


def cancel_order(email, order_id):
    """ยกเลิกคำสั่งซื้อของตนเอง โดยเพิ่มแถวใหม่ ไม่แก้คำสั่งซื้อเดิม"""
    owned = [o["รหัสคำสั่งซื้อ"] for o in load_orders() if o["อีเมล"] == email]
    if order_id not in owned:
        raise ValueError("ไม่พบคำสั่งซื้อนี้")
    cancels = load_cancels()
    if order_id in [c["รหัสคำสั่งซื้อ"] for c in cancels]:
        raise ValueError("คำสั่งซื้อนี้ยกเลิกไปแล้ว")
    cancel = {
        "รหัสคำสั่งซื้อ": order_id,
        "วันเวลา": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "อีเมล": email,
    }
    previous = cancels[-1]["รหัสตรวจสอบ"] if cancels else ""
    cancel["รหัสตรวจสอบ"] = make_cancel_checksum(cancel, previous)
    append_csv(CANCEL_FILE, CANCEL_COLUMNS, [cancel])
    return cancel


def get_order_history(email):
    """ประวัติสั่งซื้อของผู้ใช้คนเดียว เรียงจากล่าสุดไปเก่าสุด"""
    orders = [o for o in load_orders() if o["อีเมล"] == email]
    cancels = get_cancel_times()
    for order in orders:
        order["เวลายกเลิก"] = cancels.get(order["รหัสคำสั่งซื้อ"], "")
        if order["เวลายกเลิก"]:
            order["สถานะ"] = CANCELLED

    def order_time(order):
        return order["วันเวลา"] + order["รหัสคำสั่งซื้อ"]

    orders.sort(key=order_time, reverse=True)
    return orders


def count_units(items):
    return sum(safe_int(i["จำนวน"]) for i in items)
