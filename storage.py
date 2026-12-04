"""storage.py - อ่าน/เขียนไฟล์ CSV ทั้งหมดของโปรแกรม"""
import csv
import os
import shutil
from datetime import datetime

# อ้างอิงตำแหน่งจากไฟล์โปรแกรม จึงรันจากโฟลเดอร์ใดก็ได้
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
BACKUP_DIR = os.path.join(BASE_DIR, "backups")
EXPORT_DIR = os.path.join(BASE_DIR, "exports")


class StorageError(Exception):
    """เกิดเมื่ออ่านหรือเขียนไฟล์ไม่สำเร็จ"""


def data_path(filename):
    return os.path.join(DATA_DIR, filename)


def read_csv(filename, columns, required=False):
    """อ่าน CSV เป็น list ของ dict ถ้าไม่พบไฟล์ คืน [] (หรือแจ้ง error ถ้า required)"""
    path = data_path(filename)
    if not os.path.exists(path):
        if required:
            raise StorageError("ไม่พบไฟล์ " + path)
        return []

    # utf-8-sig = ไฟล์ปกติของโปรแกรม, cp874 = ไฟล์ที่ Excel ภาษาไทยบันทึก
    for encoding in ("utf-8-sig", "cp874"):
        try:
            rows = []
            with open(path, "r", encoding=encoding, newline="") as f:
                reader = csv.DictReader(f)
                header = reader.fieldnames or []
                missing = [c for c in columns if c not in header]
                if missing:
                    raise StorageError(
                        filename + " ขาดคอลัมน์: " + ", ".join(missing)
                    )
                for row in reader:
                    clean = {}
                    for col in columns:
                        clean[col] = (row[col] or "").strip()
                    rows.append(clean)
            return rows
        except UnicodeDecodeError:
            continue
        except (OSError, csv.Error) as e:
            raise StorageError("อ่านไฟล์ " + filename + " ไม่ได้: " + str(e))
    raise StorageError("ไฟล์ " + filename + " ไม่ได้เข้ารหัสแบบ UTF-8")


def write_csv(filename, columns, rows):
    """เขียนทับทั้งไฟล์ โดยเขียนลงไฟล์ชั่วคราวก่อนเพื่อไม่ให้ข้อมูลเดิมเสียหาย"""
    path = data_path(filename)
    temp_path = path + ".tmp"
    try:
        os.makedirs(DATA_DIR, exist_ok=True)
        with open(temp_path, "w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=columns)
            writer.writeheader()
            writer.writerows(rows)
        os.replace(temp_path, path)
    except OSError as e:
        raise StorageError(
            "บันทึก " + filename + " ไม่ได้ (อาจเปิดค้างใน Excel): " + str(e)
        )


def append_csv(filename, columns, rows):
    """เพิ่มข้อมูลต่อท้ายไฟล์ (โหมด a) ไม่แตะข้อมูลเดิม"""
    path = data_path(filename)
    try:
        os.makedirs(DATA_DIR, exist_ok=True)
        is_new = not os.path.exists(path) or os.path.getsize(path) == 0
        with open(path, "a", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=columns)
            if is_new:
                writer.writeheader()
            writer.writerows(rows)
    except OSError as e:
        raise StorageError(
            "บันทึก " + filename + " ไม่ได้ (อาจเปิดค้างใน Excel): " + str(e)
        )


def backup_file(filename):
    """สำรองไฟล์ไว้ใน backups/ ก่อนแก้ไข คืนชื่อไฟล์สำรอง"""
    path = data_path(filename)
    if not os.path.exists(path):
        return ""
    name = datetime.now().strftime("%Y%m%d_%H%M%S_%f") + "_" + filename
    try:
        os.makedirs(BACKUP_DIR, exist_ok=True)
        shutil.copy2(path, os.path.join(BACKUP_DIR, name))
    except OSError as e:
        raise StorageError("สำรองไฟล์ไม่ได้: " + str(e))
    return name


def export_text(filename, text):
    """บันทึกเอกสาร .txt ลง exports/ คืนตำแหน่งไฟล์"""
    path = os.path.join(EXPORT_DIR, filename)
    try:
        os.makedirs(EXPORT_DIR, exist_ok=True)
        with open(path, "w", encoding="utf-8-sig") as f:
            f.write(text + "\n")
    except OSError as e:
        raise StorageError("ส่งออกเอกสารไม่ได้: " + str(e))
    return path


def copy_image(source_path, prefix):
    """คัดลอกรูปยาเข้า data/images คืนตำแหน่งแบบ relative"""
    source_path = os.path.expanduser(source_path.strip().strip("'\""))
    ext = os.path.splitext(source_path)[1].lower()
    if ext not in (".png", ".jpg", ".jpeg", ".webp"):
        raise StorageError("รองรับเฉพาะไฟล์ png, jpg, jpeg, webp")
    if not os.path.isfile(source_path):
        raise StorageError("ไม่พบไฟล์รูป: " + source_path)
    name = prefix + "_" + datetime.now().strftime("%Y%m%d%H%M%S%f") + ext
    try:
        os.makedirs(os.path.join(DATA_DIR, "images"), exist_ok=True)
        shutil.copy2(source_path, os.path.join(DATA_DIR, "images", name))
    except OSError as e:
        raise StorageError("คัดลอกรูปไม่ได้: " + str(e))
    return "images/" + name


def safe_int(text, default=0):
    """แปลงข้อความเป็นจำนวนเต็ม ถ้าแปลงไม่ได้คืนค่า default"""
    try:
        return int(text)
    except (TypeError, ValueError):
        return default
