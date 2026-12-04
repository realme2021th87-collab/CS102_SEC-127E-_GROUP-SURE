"""account.py - สมัครสมาชิก เข้าสู่ระบบ ลืมรหัสผ่าน และข้อมูลสุขภาพ"""
import hashlib
import hmac
import re
import secrets
import time
from storage import read_csv, write_csv, append_csv

USER_FILE = "users.csv"
HEALTH_FILE = "health_profiles.csv"
USER_COLUMNS = ["อีเมล", "ชื่อ", "เบอร์โทร", "บทบาท", "salt", "รหัสผ่านเข้ารหัส"]
HEALTH_COLUMNS = ["อีเมล", "ประเภท", "รายการ", "รายละเอียด"]
PATIENT, DOCTOR = "คนไข้", "แพทย์"
DISEASE, ALLERGY, ILLNESS = "โรคประจำตัว", "แพ้ยา", "เจ็บป่วยร้ายแรง/ผ่าตัด"
NONE_TEXT = "ไม่มี"
# (ประเภท, คำถาม, คำถามรายละเอียด)
HEALTH_SECTIONS = (
    (DISEASE, "ชื่อโรคประจำตัว", ""),
    (ALLERGY, "ชื่อยาที่แพ้", "อาการเมื่อแพ้"),
    (ILLNESS, "โรค/อาการ/การผ่าตัด", "รักษามานานประมาณเท่าไหร่"),
)
OTP_SECONDS = 300


def hash_password(password, salt):
    """เข้ารหัสทางเดียว จึงไม่เก็บรหัสผ่านจริงในไฟล์"""
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 100000).hex()


# ---------- ตรวจรูปแบบ: คืน '' ถ้าถูกต้อง หรือข้อความบอกสาเหตุ ----------
def check_email(email):
    if re.fullmatch(r"[\w.+-]+@[\w-]+(\.[\w-]+)+", email, re.ASCII):
        return ""
    return "รูปแบบอีเมลไม่ถูกต้อง เช่น name@example.com"


def check_phone(phone):
    if re.fullmatch(r"0[0-9]{8,9}", phone):
        return ""
    return "เบอร์โทรต้องขึ้นต้นด้วย 0 และมี 9-10 หลัก"


def check_password(password):
    if len(password) < 8:
        return "รหัสผ่านต้องยาวอย่างน้อย 8 ตัว"
    if not any(c.isalpha() for c in password) or not any(c.isdigit() for c in password):
        return "รหัสผ่านต้องมีทั้งตัวอักษรและตัวเลข"
    return ""


# ---------- บัญชีผู้ใช้ ----------
def load_users():
    return read_csv(USER_FILE, USER_COLUMNS)


def find_user(email):
    for user in load_users():
        if user["อีเมล"] == email.strip().lower():
            return user
    return None


def register(name, email, phone, password, role=PATIENT):
    email = email.strip().lower()
    if find_user(email):
        raise ValueError("อีเมลนี้ถูกใช้สมัครแล้ว")
    salt = secrets.token_hex(16)
    user = {
        "อีเมล": email, "ชื่อ": name, "เบอร์โทร": phone, "บทบาท": role,
        "salt": salt, "รหัสผ่านเข้ารหัส": hash_password(password, salt),
    }
    append_csv(USER_FILE, USER_COLUMNS, [user])
    return user


def login(email, password, role):
    """คืนข้อมูลผู้ใช้ถ้าอีเมล รหัสผ่าน และบทบาทตรงกัน ไม่เช่นนั้นคืน None"""
    user = find_user(email)
    if user is None or user["บทบาท"] != role:
        return None
    if hmac.compare_digest(hash_password(password, user["salt"]), user["รหัสผ่านเข้ารหัส"]):
        return user
    return None


def change_password(email, new_password):
    users = load_users()
    for user in users:
        if user["อีเมล"] == email.strip().lower():
            user["salt"] = secrets.token_hex(16)
            user["รหัสผ่านเข้ารหัส"] = hash_password(new_password, user["salt"])
    write_csv(USER_FILE, USER_COLUMNS, users)


def create_otp():
    """คืน tuple (รหัส 6 หลัก, เวลาหมดอายุ)"""
    return (str(secrets.randbelow(1000000)).zfill(6), time.time() + OTP_SECONDS)


def verify_otp(otp, typed):
    code, expire_time = otp
    return time.time() <= expire_time and hmac.compare_digest(code.encode(), typed.encode())


# ---------- ข้อมูลสุขภาพ ----------
def load_health(email):
    return [r for r in read_csv(HEALTH_FILE, HEALTH_COLUMNS) if r["อีเมล"] == email]


def has_health_profile(email):
    """กรอกครบทั้ง 3 ส่วนแล้วหรือยัง"""
    done = [r["ประเภท"] for r in load_health(email)]
    return all(section[0] in done for section in HEALTH_SECTIONS)


def save_health(email, entries):
    """บันทึกข้อมูลสุขภาพ entries = list ของ (ประเภท, รายการ, รายละเอียด)
    ข้อมูลเดิมคงอยู่ ยกเว้นแถว 'ไม่มี' ที่ถูกแทนด้วยข้อมูลจริง"""
    rows = read_csv(HEALTH_FILE, HEALTH_COLUMNS)
    for kind, name, detail in entries:
        rows = [
            r for r in rows
            if not (r["อีเมล"] == email and r["ประเภท"] == kind
                    and r["รายการ"] == NONE_TEXT)
        ]
        rows.append({"อีเมล": email, "ประเภท": kind, "รายการ": name, "รายละเอียด": detail})
    write_csv(HEALTH_FILE, HEALTH_COLUMNS, rows)


def get_health_names(email, kind):
    """รายชื่อของประเภทที่ระบุ ไม่รวม 'ไม่มี' เช่น ยาที่แพ้ทั้งหมด"""
    return [
        r["รายการ"] for r in load_health(email)
        if r["ประเภท"] == kind and r["รายการ"] != NONE_TEXT
    ]


def format_health(email):
    """ข้อความสรุปข้อมูลสุขภาพ เป็น list บรรทัดละ 1 ประเภท"""
    rows, lines = load_health(email), []
    for kind, _, _ in HEALTH_SECTIONS:
        values = []
        for r in rows:
            if r["ประเภท"] == kind:
                detail = " (" + r["รายละเอียด"] + ")" if r["รายละเอียด"] else ""
                values.append(r["รายการ"] + detail)
        lines.append(kind + ": " + (", ".join(values) or "ยังไม่ได้กรอก"))
    return lines
