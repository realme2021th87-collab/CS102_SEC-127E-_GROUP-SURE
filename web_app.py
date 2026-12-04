"""web_app.py - เปิดระบบเป็นหน้าแอปในเบราว์เซอร์ (ใช้โมดูลและข้อมูลชุดเดียวกับ main.py)
รันด้วย: python3 web_app.py   แล้วเบราว์เซอร์จะเปิดให้เอง
"""
import base64
import binascii
import json
import os
import secrets
import sys
import tempfile
import threading
import webbrowser
from http import cookies
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote

import account
import clinic
import inventory
import medicine
import notifications
import orders
from account import ALLERGY, DOCTOR, HEALTH_SECTIONS, NONE_TEXT, PATIENT
from helpers import parse_date
from inventory import CABINET_FILE, SHOPPING_FILE
from medicine import INGREDIENT, MEDICINE_COLUMNS, NAME, USAGE, WARNING
from storage import BASE_DIR, DATA_DIR, StorageError, copy_image, safe_int

HOST, PORT = "127.0.0.1", 8000      # เปิดให้ใช้เฉพาะเครื่องนี้
MAX_BODY = 8 * 1024 * 1024
WEB_FILES = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/style.css": ("style.css", "text/css; charset=utf-8"),
    "/app.js": ("app.js", "text/javascript; charset=utf-8"),
    "/i18n.js": ("i18n.js", "text/javascript; charset=utf-8"),
    "/lang_medicines.js": ("lang_medicines.js", "text/javascript; charset=utf-8"),
}
IMAGE_TYPES = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp"}
sessions = {}                        # token -> อีเมล
otps = {}                            # อีเมล -> [otp, จำนวนครั้งที่เหลือ]
lock = threading.Lock()              # ทำทีละคำขอ ป้องกันเขียนไฟล์ชนกัน


class LoginRequired(Exception):
    """ยังไม่ได้เข้าสู่ระบบ หรือไม่มีสิทธิ์"""


# ==================== ตรวจข้อมูลที่ส่งมาจากหน้าเว็บ ====================
def get_text(data, key, label="", required=True, max_len=500):
    value = data.get(key, "")
    if not isinstance(value, str):
        raise ValueError((label or key) + " ไม่ถูกต้อง")
    value = " ".join(value.split())
    if required and value == "":
        raise ValueError("กรุณากรอก" + (label or key))
    if len(value) > max_len:
        raise ValueError((label or key) + " ยาวเกินไป")
    return value


def get_int(data, key, label, low, high):
    try:
        number = int(str(data.get(key, "")).strip())
    except ValueError:
        raise ValueError(label + " ต้องเป็นตัวเลขจำนวนเต็ม")
    if not low <= number <= high:
        raise ValueError(label + " ต้องอยู่ระหว่าง " + str(low) + " ถึง " + str(high))
    return number


def get_password(data, key):
    value = data.get(key, "")
    if not isinstance(value, str):
        raise ValueError("รหัสผ่านไม่ถูกต้อง")
    return value.strip()


def get_medicine(data, medicines):
    med = medicine.find_by_number(medicines, get_int(data, "number", "ลำดับยา", 1, 99999))
    if med is None:
        raise ValueError("ไม่พบยานี้ในคลัง")
    return med


def check(problem):
    if problem:
        raise ValueError(problem)


def read_health_form(data):
    """ตรวจแบบฟอร์มสุขภาพ คืน list ของ (ประเภท, รายการ, รายละเอียด)"""
    form, entries = data.get("sections"), []
    if not isinstance(form, dict):
        raise ValueError("ข้อมูลสุขภาพไม่ถูกต้อง")
    for kind, _, detail_label in HEALTH_SECTIONS:
        section = form.get(kind)
        if not isinstance(section, dict):
            raise ValueError("กรุณากรอก" + kind)
        if section.get("none") is True:
            entries.append((kind, NONE_TEXT, ""))
            continue
        items = section.get("items")
        if not isinstance(items, list) or not items:
            raise ValueError("กรุณากรอก" + kind + " หรือเลือกไม่มี")
        for item in items:
            entries.append(read_health_item(kind, detail_label, item))
    return entries


def read_health_item(kind, detail_label, item):
    if not isinstance(item, dict):
        raise ValueError(kind + " ไม่ถูกต้อง")
    name = get_text(item, "name", kind, max_len=200)
    if name == NONE_TEXT:
        raise ValueError("ถ้าไม่มี ให้ติ๊กช่อง ไม่มี")
    detail = get_text(item, "detail", detail_label, required=detail_label != "", max_len=200)
    return (kind, name, detail if detail_label else "")


# ==================== เตรียมข้อมูลส่งให้หน้าเว็บ ====================
def medicine_view(med, allergies):
    view = dict(med)
    view["number"] = safe_int(med["ลำดับ"])
    view["route"] = medicine.classify_route(med)
    view["flags"] = medicine.get_risk_flags([med])
    view["allergy"] = medicine.match_allergies(med, allergies)
    return view


def visit_views(email):
    tampered, all_drugs = clinic.find_tampered(), clinic.load_drugs()
    views = []
    for visit in clinic.get_history(email):
        view = {k: v for k, v in visit.items() if k != "รหัสตรวจสอบ"}
        view["drugs"] = clinic.get_drugs(visit["รหัสการรักษา"], all_drugs)
        view["tampered"] = visit["รหัสการรักษา"] in tampered
        views.append(view)
    return views


def order_views(email):
    tampered, all_items = orders.find_tampered_orders(), orders.load_order_items()
    views = []
    for order in orders.get_order_history(email):
        view = {k: v for k, v in order.items() if k != "รหัสตรวจสอบ"}
        view["items"] = orders.get_items(order["รหัสคำสั่งซื้อ"], all_items)
        view["units"] = orders.count_units(view["items"])
        view["tampered"] = order["รหัสคำสั่งซื้อ"] in tampered
        views.append(view)
    return views


def build_state(user):
    """ข้อมูลทั้งหมดที่ผู้ใช้คนนี้มีสิทธิ์เห็น"""
    if user is None:
        return {"user": None}
    email, role = user["อีเมล"], user["บทบาท"]
    medicines = medicine.load_medicines()
    state = {
        "user": {"name": user["ชื่อ"], "email": email, "role": role},
        "sections": [list(s) for s in HEALTH_SECTIONS],
    }
    if role == DOCTOR:
        state["medicines"] = [medicine_view(m, []) for m in medicines]
        state["patients"] = [
            {"name": u["ชื่อ"], "email": u["อีเมล"]}
            for u in account.load_users() if u["บทบาท"] == PATIENT
        ]
        bad = clinic.find_tampered()
        state["integrity"] = {"total": len(clinic.load_visits()), "bad": bad}
        return state
    allergies = account.get_health_names(email, ALLERGY)
    cabinet = inventory.load_items(CABINET_FILE, email)
    for item in cabinet:
        item["status"] = inventory.expiry_status(item["วันหมดอายุ"])
        item["days"] = inventory.days_left(item["วันหมดอายุ"])
    audit = inventory.audit_cabinet(medicines, cabinet)
    categories, routes, risks = medicine.summarize(medicines)
    state.update({
        "medicines": [medicine_view(m, allergies) for m in medicines],
        "categoryNames": medicine.get_categories(medicines),
        "riskNames": [f[0] for f in medicine.RISK_FLAGS],
        "cabinet": cabinet,
        "shopping": inventory.load_items(SHOPPING_FILE, email),
        "audit": {
            "expired": audit["expired"], "soon": audit["soon"], "empty": audit["empty"],
            "missing": [safe_int(m["ลำดับ"]) for m in audit["missing"]],
        },
        "summary": {"categories": categories, "routes": routes, "risks": risks},
        "needHealth": not account.has_health_profile(email),
        "health": account.load_health(email),
        "healthLines": account.format_health(email),
        "orders": order_views(email),
        "notices": notifications.build_notifications(email, medicines),
    })
    return state


# ==================== คำสั่งที่ไม่ต้องเข้าสู่ระบบ ====================
def api_register(data):
    name = get_text(data, "name", "ชื่อ-นามสกุล", max_len=200)
    email = get_text(data, "email", "อีเมล", max_len=200)
    phone = get_text(data, "phone", "เบอร์โทรศัพท์", max_len=20)
    password = get_password(data, "password")
    check(account.check_email(email))
    check(account.check_phone(phone))
    check(account.check_password(password))
    if password != get_password(data, "confirm"):
        raise ValueError("รหัสผ่านทั้งสองครั้งไม่ตรงกัน")
    account.register(name, email, phone, password)
    return {"message": "สมัครสำเร็จ กรุณาเข้าสู่ระบบ"}


def api_forgot(data):
    email = get_text(data, "email", "อีเมล", max_len=200).lower()
    check(account.check_email(email))
    if account.find_user(email) is None:
        raise ValueError("ไม่พบอีเมลนี้ในระบบ")
    otps[email] = [account.create_otp(), 3]
    return {"otp": otps[email][0][0]}       # จำลองอีเมล จึงส่งกลับไปแสดงบนจอ


def api_reset(data):
    email = get_text(data, "email", "อีเมล", max_len=200).lower()
    if email not in otps:
        raise ValueError("กรุณาขอรหัส OTP ใหม่")
    password = get_password(data, "password")
    check(account.check_password(password))
    if password != get_password(data, "confirm"):
        raise ValueError("รหัสผ่านทั้งสองครั้งไม่ตรงกัน")
    if not account.verify_otp(otps[email][0], get_text(data, "otp", "รหัส OTP", max_len=10)):
        otps[email][1] -= 1
        left = otps[email][1]
        if left == 0:
            del otps[email]
        raise ValueError("OTP ไม่ถูกต้องหรือหมดเวลา เหลือ " + str(left) + " ครั้ง")
    account.change_password(email, password)
    del otps[email]
    for token in [t for t, e in sessions.items() if e == email]:
        del sessions[token]
    return {"message": "ตั้งรหัสผ่านใหม่แล้ว กรุณาเข้าสู่ระบบ"}


# ==================== คำสั่งของคนไข้ ====================
def api_onboarding(user, data):
    if account.has_health_profile(user["อีเมล"]):
        raise ValueError("กรอกข้อมูลสุขภาพแล้ว")
    account.save_health(user["อีเมล"], read_health_form(data))
    return {"message": "บันทึกข้อมูลสุขภาพแล้ว"}


def api_health_add(user, data):
    kind = get_text(data, "kind", "ประเภท")
    for name, _, detail_label in HEALTH_SECTIONS:
        if name == kind:
            entry = read_health_item(kind, detail_label, data)
            account.save_health(user["อีเมล"], [entry])
            return {"message": "เพิ่มข้อมูลสุขภาพแล้ว"}
    raise ValueError("ประเภทไม่ถูกต้อง")


def api_cabinet_add(user, data):
    med = get_medicine(data, medicine.load_medicines())
    total = inventory.save_item(CABINET_FILE, user["อีเมล"], med[NAME], 1, increment=True)
    return {"message": "เพิ่มในกล่องยาแล้ว (จำนวน " + str(total) + ")"}


def save_upload(data_url, prefix):
    """แปลงรูปที่อัปโหลดเป็นไฟล์ชั่วคราว แล้วคัดลอกเข้า data/images"""
    if not isinstance(data_url, str) or data_url == "":
        return ""
    head, _, body = data_url.partition(",")
    extensions = {"data:image/png;base64": ".png", "data:image/jpeg;base64": ".jpg", "data:image/webp;base64": ".webp"}
    if head not in extensions:
        raise ValueError("รองรับเฉพาะไฟล์ PNG, JPG, WEBP")
    try:
        content = base64.b64decode(body, validate=True)
    except (binascii.Error, ValueError):
        raise ValueError("ไฟล์รูปเสียหาย")
    if len(content) > 5 * 1024 * 1024:
        raise ValueError("รูปต้องไม่เกิน 5 MB")
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "upload" + extensions[head])
        with open(path, "wb") as f:
            f.write(content)
        return copy_image(path, prefix)


def api_cabinet_save(user, data):
    med = get_medicine(data, medicine.load_medicines())
    qty = get_int(data, "qty", "จำนวน", 0, 999)
    expiry = get_text(data, "expiry", "วันหมดอายุ", required=False, max_len=10)
    if expiry:
        try:
            expiry = parse_date(expiry).isoformat()
        except ValueError:
            raise ValueError("วันหมดอายุไม่ถูกต้อง")
    note = get_text(data, "note", "หมายเหตุ", required=False, max_len=200)
    image = save_upload(data.get("image", ""), "med" + med["ลำดับ"])
    inventory.save_item(
        CABINET_FILE, user["อีเมล"], med[NAME], qty,
        วันหมดอายุ=expiry, รูปภาพ=image, หมายเหตุ=note,
    )
    message = "บันทึก '" + med[NAME] + "' แล้ว"
    if expiry and inventory.days_left(expiry) < 0:
        return {"message": message + " แต่ยานี้หมดอายุแล้ว ห้ามใช้", "danger": True}
    return {"message": message}


def api_cabinet_remove(user, data):
    if not inventory.remove_item(CABINET_FILE, user["อีเมล"], get_text(data, "name", "ชื่อยา")):
        raise ValueError("ไม่พบยานี้ในกล่อง")
    return {"message": "นำออกจากกล่องยาแล้ว"}


def api_shopping_add(user, data):
    med = get_medicine(data, medicine.load_medicines())
    qty = get_int(data, "qty", "จำนวน", 1, 999)
    note = get_text(data, "note", "หมายเหตุ", required=False, max_len=200)
    inventory.save_item(
        SHOPPING_FILE, user["อีเมล"], med[NAME], qty, increment=True, หมายเหตุ=note
    )
    allergy = medicine.match_allergies(med, account.get_health_names(user["อีเมล"], ALLERGY))
    if allergy:
        return {"message": "เพิ่มแล้ว แต่ยานี้ตรงกับประวัติแพ้ยา: " + ", ".join(allergy), "danger": True}
    return {"message": "เพิ่ม '" + med[NAME] + "' ในรายการซื้อแล้ว"}


def api_shopping_set(user, data):
    name = get_text(data, "name", "ชื่อยา")
    names = [i["ชื่อยา"] for i in inventory.load_items(SHOPPING_FILE, user["อีเมล"])]
    if name not in names:
        raise ValueError("ไม่พบยานี้ในรายการซื้อ")
    qty = get_int(data, "qty", "จำนวน", 1, 999)
    note = get_text(data, "note", "หมายเหตุ", required=False, max_len=200)
    # ค่าว่างแปลว่า 'คงเดิม' จึงส่งช่องว่างเมื่อผู้ใช้ลบหมายเหตุ (ตอนอ่านจะถูกตัดออก)
    inventory.save_item(SHOPPING_FILE, user["อีเมล"], name, qty, หมายเหตุ=note or " ")
    return {}


def api_shopping_remove(user, data):
    if not inventory.remove_item(SHOPPING_FILE, user["อีเมล"], get_text(data, "name", "ชื่อยา")):
        raise ValueError("ไม่พบยานี้ในรายการซื้อ")
    return {"message": "ลบออกจากรายการซื้อแล้ว"}


def api_shopping_clear(user, data):
    inventory.clear_items(SHOPPING_FILE, user["อีเมล"])
    return {"message": "ล้างรายการซื้อแล้ว"}


def api_sheet(user, data):
    """ข้อความใบยื่นร้านขายยา สำหรับคัดลอกและดาวน์โหลด .txt"""
    text = inventory.build_pharmacy_sheet(
        medicine.load_medicines(), inventory.load_items(SHOPPING_FILE, user["อีเมล"]),
        get_text(data, "title", "หัวข้อ", max_len=200),
        get_text(data, "symptoms", "อาการ", required=False),
        get_text(data, "health", "ประวัติแพ้ยา", required=False, max_len=1000),
    )
    return {"text": text}


def api_order_save(user, data):
    """สั่งซื้อยา: ย้ายรายการซื้อที่อยู่ในระบบไปเป็นประวัติการสั่งซื้อ"""
    order = orders.place_order(
        user, medicine.load_medicines(),
        get_text(data, "title", "หัวข้อ", max_len=200),
        get_text(data, "symptoms", "อาการ", required=False),
        get_text(data, "health", "ประวัติแพ้ยา", required=False, max_len=1000),
        "แอป",
    )
    return {"message": "สั่งซื้อยา " + order["รหัสคำสั่งซื้อ"] + " สำเร็จ"}


def api_order_cancel(user, data):
    """ยกเลิกคำสั่งซื้อของผู้ใช้คนนี้"""
    cancel = orders.cancel_order(user["อีเมล"], get_text(data, "id", "เลขที่คำสั่งซื้อ"))
    return {"message": "ยกเลิกคำสั่งซื้อ " + cancel["รหัสคำสั่งซื้อ"] + " แล้ว"}


def api_notify_read(user, data):
    """บันทึกว่าอ่านการแจ้งเตือนแล้ว เฉพาะรายการที่หน้าแอปแสดงอยู่"""
    shown = data.get("ids")
    if not isinstance(shown, list):
        raise ValueError("ข้อมูลไม่ถูกต้อง")
    notices = notifications.build_notifications(user["อีเมล"], medicine.load_medicines())
    notifications.mark_read(user["อีเมล"], [n for n in notices if n["id"] in shown])
    return {}


def safety_report(numbers, allergies):
    medicines, selected = medicine.load_medicines(), []
    if not isinstance(numbers, list):
        raise ValueError("รายการยาไม่ถูกต้อง")
    for number in numbers:
        med = medicine.find_by_number(medicines, safe_int(number))
        if med and med not in selected:
            selected.append(med)
    return selected, {
        "duplicates": medicine.find_duplicates(selected),
        "flags": medicine.get_risk_flags(selected),
        "details": [
            {"name": m[NAME], "warning": m[WARNING], "allergy": medicine.match_allergies(m, allergies)}
            for m in selected
        ],
    }


def api_check(user, data):
    allergies = account.get_health_names(user["อีเมล"], ALLERGY)
    selected, report = safety_report(data.get("numbers"), allergies)
    if len(selected) < 2:
        raise ValueError("ต้องเลือกยาอย่างน้อย 2 รายการ")
    return report


def api_add_medicine(user, data):
    new_data = {}
    for col in MEDICINE_COLUMNS[1:]:
        required = col in ("หมวดหมู่", NAME, INGREDIENT, WARNING, USAGE)
        new_data[col] = get_text(data, col, col, required=required)
    row = medicine.add_medicine(medicine.load_medicines(), new_data)
    return {"message": "เพิ่มยาลำดับ " + row["ลำดับ"] + " และสำรองไฟล์เดิมแล้ว"}


# ==================== คำสั่งของแพทย์ ====================
def get_patient(data):
    patient = account.find_user(get_text(data, "email", "คนไข้"))
    if patient is None or patient["บทบาท"] != PATIENT:
        raise ValueError("ไม่พบคนไข้")
    return patient


def api_patient(user, data):
    patient = get_patient(data)
    email = patient["อีเมล"]
    return {
        "name": patient["ชื่อ"], "email": email,
        "complete": account.has_health_profile(email),
        "healthLines": account.format_health(email),
        "allergies": account.get_health_names(email, ALLERGY),
        "visits": visit_views(email),
    }


def api_precheck(user, data):
    """ตรวจแพ้ยาและสารซ้ำก่อนแพทย์บันทึก"""
    allergies = account.get_health_names(get_patient(data)["อีเมล"], ALLERGY)
    return safety_report(data.get("numbers"), allergies)[1]


def api_treat(user, data):
    patient = get_patient(data)
    symptom = get_text(data, "symptom", "อาการที่มาพบแพทย์")
    diagnosis = get_text(data, "diagnosis", "คำวินิจฉัย")
    advice = get_text(data, "advice", "คำแนะนำ")
    rows, medicines, drugs, numbers = data.get("drugs"), medicine.load_medicines(), [], []
    if not isinstance(rows, list):
        raise ValueError("รายการยาไม่ถูกต้อง")
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("รายการยาไม่ถูกต้อง")
        med = get_medicine(row, medicines)
        if med["ลำดับ"] in numbers:
            raise ValueError("สั่งยาซ้ำ: " + med[NAME])
        numbers.append(med["ลำดับ"])
        usage = get_text(row, "usage", "วิธีใช้", required=False)
        drugs.append({
            "ชื่อยา": med[NAME], "สรรพคุณ": med["สรรพคุณ"],
            "วิธีใช้": usage or med[USAGE] or "ตามฉลาก",
            "จำนวน": str(get_int(row, "qty", "จำนวนยา", 1, 999)), "คำเตือน": med[WARNING],
        })
    allergies = account.get_health_names(patient["อีเมล"], ALLERGY)
    report = safety_report(numbers, allergies)[1]
    risky = report["duplicates"] or any(d["allergy"] for d in report["details"])
    if risky and data.get("confirm") is not True:
        raise ValueError("พบยาที่แพ้หรือสารซ้ำ กรุณาติ๊กยืนยันก่อนบันทึก")
    visit = clinic.save_visit(patient, user, symptom, diagnosis, advice, drugs)
    return {"message": "บันทึก " + visit["รหัสการรักษา"] + " เวลา " + visit["วันเวลา"]}


PUBLIC_API = {"register": api_register, "forgot": api_forgot, "reset": api_reset}
PATIENT_API = {
    "onboarding": api_onboarding, "health_add": api_health_add,
    "cabinet_add": api_cabinet_add, "cabinet_save": api_cabinet_save,
    "cabinet_remove": api_cabinet_remove, "shopping_add": api_shopping_add,
    "shopping_set": api_shopping_set, "shopping_remove": api_shopping_remove,
    "shopping_clear": api_shopping_clear, "sheet": api_sheet, "check": api_check,
    "add_medicine": api_add_medicine,
    "notify_read": api_notify_read, "order_save": api_order_save, "order_cancel": api_order_cancel,
}
DOCTOR_API = {"patient": api_patient, "precheck": api_precheck, "treat": api_treat}


# ==================== ตัวรับคำขอจากเบราว์เซอร์ ====================
class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send_bytes(self, status, content, content_type, cookie=None):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        if cookie:
            self.send_header("Set-Cookie", cookie)
        self.end_headers()
        self.wfile.write(content)

    def send_json(self, status, data, cookie=None):
        content = json.dumps(data, ensure_ascii=False).encode()
        self.send_bytes(status, content, "application/json; charset=utf-8", cookie)

    def get_token(self):
        jar = cookies.SimpleCookie()
        try:
            jar.load(self.headers.get("Cookie", ""))
        except cookies.CookieError:
            return ""
        return jar["medapp"].value if "medapp" in jar else ""

    def get_user(self):
        email = sessions.get(self.get_token())
        return account.find_user(email) if email else None

    def is_local(self):
        """รับเฉพาะคำขอที่เปิดผ่านชื่อเครื่องนี้"""
        return self.headers.get("Host", "") in (
            HOST + ":" + str(self.server.server_port), "localhost:" + str(self.server.server_port)
        )

    def do_GET(self):
        if not self.is_local():
            return self.send_json(403, {"error": "ไม่อนุญาต"})
        path = unquote(self.path.split("?")[0])
        try:
            if path in WEB_FILES:
                name, content_type = WEB_FILES[path]
                with open(os.path.join(BASE_DIR, "web", name), "rb") as f:
                    return self.send_bytes(200, f.read(), content_type)
            with lock:
                user = self.get_user()
                if path == "/api/state":
                    return self.send_json(200, build_state(user))
                if path == "/api/notices":      # หน้าแอปเรียกเป็นระยะเพื่ออัปเดต
                    if user is None or user["บทบาท"] != PATIENT:
                        return self.send_json(200, {"notices": []})
                    return self.send_json(200, {"notices": notifications.build_notifications(
                        user["อีเมล"], medicine.load_medicines())})
                if path.startswith("/images/") and user:
                    return self.send_image(user, path[1:])
        except (StorageError, OSError) as e:
            return self.send_json(500, {"error": str(e)})
        self.send_json(404, {"error": "ไม่พบหน้านี้"})

    def send_image(self, user, name):
        """ส่งรูปเฉพาะที่อยู่ในกล่องยาของผู้ใช้คนนี้"""
        owned = [i["รูปภาพ"] for i in inventory.load_items(CABINET_FILE, user["อีเมล"])]
        path = os.path.join(DATA_DIR, "images", os.path.basename(name))
        ext = os.path.splitext(path)[1].lower()
        if name not in owned or ext not in IMAGE_TYPES or not os.path.isfile(path):
            return self.send_json(404, {"error": "ไม่พบรูป"})
        with open(path, "rb") as f:
            self.send_bytes(200, f.read(), IMAGE_TYPES[ext])

    def do_POST(self):
        if not self.is_local() or not self.headers.get("Content-Type", "").startswith("application/json"):
            return self.send_json(403, {"error": "ไม่อนุญาต"})
        length = safe_int(self.headers.get("Content-Length"), -1)
        if not 0 <= length <= MAX_BODY:
            self.close_connection = True
            return self.send_json(413, {"error": "ข้อมูลใหญ่เกินไป (รูปต้องไม่เกิน 5 MB)"})
        try:
            data = json.loads(self.rfile.read(length) or b"{}")
            if not isinstance(data, dict):
                raise ValueError("ข้อมูลไม่ถูกต้อง")
            with lock:
                self.handle_api(self.path.removeprefix("/api/"), data)
        except json.JSONDecodeError:
            self.send_json(400, {"error": "ข้อมูลไม่ถูกต้อง"})
        except LoginRequired as e:
            self.send_json(401, {"error": str(e)})
        except (ValueError, StorageError) as e:
            self.send_json(400, {"error": str(e)})
        except OSError as e:
            self.send_json(500, {"error": "ระบบไฟล์มีปัญหา: " + str(e)})

    def handle_api(self, name, data):
        if name == "login":
            return self.login(data)
        if name == "logout":
            sessions.pop(self.get_token(), None)
            return self.send_json(200, {}, "medapp=; Path=/; Max-Age=0; HttpOnly; SameSite=Strict")
        if name in PUBLIC_API:
            return self.send_json(200, PUBLIC_API[name](data))
        user = self.get_user()
        if user is None:
            raise LoginRequired("กรุณาเข้าสู่ระบบ")
        table = DOCTOR_API if user["บทบาท"] == DOCTOR else PATIENT_API
        if name not in table:
            raise LoginRequired("ไม่มีสิทธิ์ใช้คำสั่งนี้")
        if user["บทบาท"] == PATIENT and name != "onboarding" and not account.has_health_profile(user["อีเมล"]):
            raise ValueError("กรุณากรอกข้อมูลสุขภาพก่อน")
        self.send_json(200, table[name](user, data))

    def login(self, data):
        role = get_text(data, "role", "ประเภทผู้ใช้")
        email = get_text(data, "email", "อีเมล", max_len=200)
        check(account.check_email(email))
        user = account.login(email, get_password(data, "password"), role)
        if user is None:
            raise ValueError("อีเมล รหัสผ่าน หรือประเภทผู้ใช้ไม่ถูกต้อง")
        sessions.pop(self.get_token(), None)
        token = secrets.token_urlsafe(32)
        sessions[token] = user["อีเมล"]
        self.send_json(200, {"message": "ยินดีต้อนรับ " + user["ชื่อ"]},
                       "medapp=" + token + "; Path=/; HttpOnly; SameSite=Strict")


class AppServer(ThreadingHTTPServer):
    daemon_threads = True
    # บน Windows ถ้าเปิดค่านี้ โปรแกรมสองตัวจะใช้พอร์ตเดียวกันได้ จึงปิดไว้
    allow_reuse_address = os.name != "nt"


def start_server():
    """หาพอร์ตว่างตั้งแต่ 8000 ถึง 8009"""
    for port in range(PORT, PORT + 10):
        try:
            return AppServer((HOST, port), Handler)
        except OSError:
            continue
    return None


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    try:
        medicine.load_medicines()
    except StorageError as e:
        print("[ผิดพลาด] " + str(e))
        return
    server = start_server()
    if server is None:
        print("[ผิดพลาด] พอร์ต 8000-8009 ถูกใช้หมด กรุณาปิดโปรแกรมอื่นก่อน")
        return
    url = "http://" + HOST + ":" + str(server.server_port)
    print("เปิดแอปแล้วที่ " + url)
    print("ปล่อยหน้าต่างนี้ไว้ขณะใช้งาน กด Ctrl+C เพื่อปิดแอป")
    if "--no-browser" not in sys.argv:
        threading.Timer(0.5, webbrowser.open, [url]).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nปิดแอปแล้ว")
    server.server_close()


if __name__ == "__main__":
    main()
