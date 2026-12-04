"""แปลง ยาสามัญประจำบ้าน.xlsx เป็น data/medicines.csv (ใช้ครั้งเดียว)
ใช้: python3 tools/convert_excel.py ตำแหน่งไฟล์.xlsx   (ต้อง pip install openpyxl)
"""
import csv
import os
import shutil
import sys

COLUMNS = [
    "ลำดับ", "หมวดหมู่", "ชื่อยา", "ชื่อสารสำคัญ/ชื่อวิทยาศาสตร์",
    "อาการเบื้องต้นที่พบ", "สรรพคุณ", "ใช้เมื่อมีอาการ",
    "ช่วงเวลาที่ควรกิน", "ข้อห้าม / ข้อควรระวัง", "วิธีการใช้งาน",
]
TARGET = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "medicines.csv"
)


def load_current_usage():
    """วิธีใช้ในไฟล์ปัจจุบัน ใช้เติมเมื่อ Excel ไม่มีคอลัมน์นี้ (เทียบตามลำดับ)"""
    if not os.path.exists(TARGET):
        return {}
    with open(TARGET, encoding="utf-8-sig", newline="") as f:
        return {row["ลำดับ"]: row["วิธีการใช้งาน"] for row in csv.DictReader(f)}


def convert(source):
    from openpyxl import load_workbook
    book = load_workbook(source, read_only=True, data_only=True)
    sheet = book["ยาสามัญประจำบ้าน"] if "ยาสามัญประจำบ้าน" in book.sheetnames else book.worksheets[0]
    rows = list(sheet.iter_rows(values_only=True))
    header = [str(h or "").strip() for h in rows[0]]
    if "ชื่อยา" not in header:
        raise ValueError("ไม่พบคอลัมน์ 'ชื่อยา' ในแถวแรก")
    usage = load_current_usage()
    result = []
    for row in rows[1:]:
        source_row = dict(zip(header, row))
        item = {c: str(source_row.get(c) if source_row.get(c) is not None else "").strip() for c in COLUMNS}
        if item["ชื่อยา"] == "":
            continue
        item["ลำดับ"] = str(len(result) + 1)
        item["วิธีการใช้งาน"] = item["วิธีการใช้งาน"] or usage.get(item["ลำดับ"], "")
        result.append(item)
    if os.path.exists(TARGET):
        shutil.copy2(TARGET, TARGET + ".bak")
    with open(TARGET, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(result)
    print("แปลงแล้ว", len(result), "รายการ ->", TARGET)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
    else:
        try:
            convert(sys.argv[1])
        except ImportError:
            print("กรุณาติดตั้งก่อน: python3 -m pip install openpyxl")
        except Exception as e:
            print("แปลงไม่สำเร็จ:", e)
