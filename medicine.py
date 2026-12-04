"""medicine.py - คลังยา: ค้นหา กรอง ตรวจสารซ้ำ คำเตือน และสรุปภาพรวม"""
import re
from storage import read_csv, write_csv, backup_file, safe_int

MEDICINE_FILE = "medicines.csv"
MEDICINE_COLUMNS = [
    "ลำดับ", "หมวดหมู่", "ชื่อยา", "ชื่อสารสำคัญ/ชื่อวิทยาศาสตร์",
    "อาการเบื้องต้นที่พบ", "สรรพคุณ", "ใช้เมื่อมีอาการ",
    "ช่วงเวลาที่ควรกิน", "ข้อห้าม / ข้อควรระวัง", "วิธีการใช้งาน",
]
NAME, INGREDIENT = "ชื่อยา", "ชื่อสารสำคัญ/ชื่อวิทยาศาสตร์"
WARNING, USAGE, CATEGORY = "ข้อห้าม / ข้อควรระวัง", "วิธีการใช้งาน", "หมวดหมู่"
SEARCH_COLUMNS = (
    NAME, INGREDIENT, "อาการเบื้องต้นที่พบ", "สรรพคุณ", "ใช้เมื่อมีอาการ", USAGE,
)

# (ชื่อธงความเสี่ยง, คำที่ใช้ค้นในข้อห้าม/ข้อควรระวัง)
RISK_FLAGS = (
    ("ง่วงซึม / งดขับขี่", ("ง่วง", "ขับขี่")),
    ("ห้ามใช้ร่วมกับแอลกอฮอล์", ("แอลกอฮอล์",)),
    ("ระวังเรื่องโรคไต", ("ไต",)),
    ("ระวังเรื่องโรคตับ", ("ตับ",)),
    ("สตรีมีครรภ์ / เด็กเล็ก", ("ครรภ์", "เด็ก", "ทารก")),
    ("ความดัน / จำกัดโซเดียม", ("ความดัน", "โซเดียม")),
    ("เบาหวาน / น้ำตาล", ("เบาหวาน", "น้ำตาล")),
    ("กลุ่มซัลฟา", ("ซัลฟา",)),
    ("กลุ่มไอโอดีน", ("ไอโอดีน",)),
)

# (คำที่ผู้ใช้อาจกรอกในประวัติแพ้ยา, คำที่ใช้ค้นในข้อมูลยา)
ALLERGY_GROUPS = (
    (("ซัลฟา", "ซัลฟ่า", "sulfa"), ("ซัลฟา", "sulfacetamide", "sulfadiazine")),
    (("พารา", "paracetamol", "acetaminophen"), ("พาราเซตามอล", "paracetamol")),
    (("แอสไพริน", "aspirin", "nsaid"), ("แอสไพริน", "aspirin", "salicylate")),
    # ยากวาดคอตามตำรับมีไอโอดีน แม้ช่องสารสำคัญไม่ได้ระบุไว้
    (("ไอโอดีน", "iodine"), ("ไอโอดีน", "iodine", "iodide", "ยากวาดคอ")),
)

# คำบอกรูปแบบยา ตัดออกก่อนเทียบ เช่น 'paracetamol syrup' = 'paracetamol'
FORM_WORDS = (
    "syrup", "patch", "ointment", "balm", "cream", "lotion", "solution",
    "tincture", "of", "enema", "suppository", "preparation",
)
# (ชื่อตำรับในคลังยา, สารสำคัญหลักที่ใช้เทียบ)
INGREDIENT_ALIASES = (
    ("soda mint", "sodium bicarbonate"),
    ("mist. carminative", "sodium bicarbonate"),
    ("normal saline", "sodium chloride"),
)


def load_medicines():
    medicines = read_csv(MEDICINE_FILE, MEDICINE_COLUMNS, required=True)
    return [m for m in medicines if m[NAME] != ""]


def find_by_number(medicines, number):
    """หายาจากลำดับ ถ้าไม่พบคืน None"""
    for med in medicines:
        if safe_int(med["ลำดับ"]) == number:
            return med
    return None


def find_by_name(medicines, name):
    for med in medicines:
        if med[NAME] == name:
            return med
    return None


def contains_any(text, words):
    text = text.lower()
    return any(word.lower() in text for word in words)


def search_medicines(medicines, keyword):
    """ค้นหาจากหลายคอลัมน์ ถ้าใส่หลายคำ ต้องพบทุกคำ"""
    words = keyword.lower().split()
    result = []
    for med in medicines:
        text = " ".join(med[c] for c in SEARCH_COLUMNS).lower()
        if all(word in text for word in words):
            result.append(med)
    return result


def classify_route(med):
    """จัดกลุ่มวิธีใช้หลักจากชื่อยาและวิธีการใช้งาน"""
    usage = med[USAGE]
    if usage == "":
        return "ไม่ระบุ"
    # ตัดคำสั่งห้ามออกก่อน ไม่ให้ 'ห้ามรับประทาน' ถูกนับเป็นยากิน
    clean = usage.replace("ห้ามรับประทาน", "").replace("ห้ามกลืน", "")
    if contains_any(med[NAME] + usage, ("หยอดตา", "ล้างตา", "หยอดยา 1-2 หยด")):
        return "ตา (หยอด/ล้าง)"
    if contains_any(med[NAME] + usage, ("เหน็บทวาร", "สวนทวาร", "ทวารหนัก")):
        return "ทวารหนัก (เหน็บ/สวน)"
    if "พลาสเตอร์" in med[NAME] or "แปะ" in usage:
        return "แปะภายนอก"
    if contains_any(usage, ("อมไว้", "กวาดในลำคอ", "เหงือก", "กระพุ้งแก้ม")):
        return "ช่องปาก/ลำคอ"
    if contains_any(clean, ("รับประทาน", "กลืน", "เคี้ยว", "จิบ", "ดื่ม")):
        return "รับประทาน"
    if "สูดดม" in usage and not usage.startswith("ทา"):
        return "สูดดม"
    return "ทา/ใช้ภายนอก"


def get_categories(medicines):
    """รายชื่อหมวดหมู่ไม่ซ้ำ เรียงตามเลขหน้าชื่อหมวด"""
    names = []
    for med in medicines:
        if med[CATEGORY] not in names:
            names.append(med[CATEGORY])

    def category_number(name):
        return safe_int(name.split(".")[0], 999)

    names.sort(key=category_number)
    return names


def filter_medicines(medicines, category="", route="", risk=""):
    """กรองตามหมวดหมู่ วิธีใช้ และข้อควรระวัง ('' = ไม่กรอง)"""
    result = []
    for med in medicines:
        if category and med[CATEGORY] != category:
            continue
        if route and classify_route(med) != route:
            continue
        if risk and risk not in get_risk_flags([med]):
            continue
        result.append(med)
    return result


def get_risk_flags(medicines):
    """รวมธงความเสี่ยงจากยาทุกตัวใน list"""
    text = " | ".join(m[WARNING] for m in medicines)
    return [flag for flag, words in RISK_FLAGS if contains_any(text, words)]


def split_ingredients(text):
    """แยกสารสำคัญเป็นรายตัว ตัดวงเล็บ ความแรง และหน่วยออก"""
    text = re.sub(r"\(.*?\)", "", text.lower())
    # (?<![a-z\d]) = ไม่ตัดเลขที่ติดชื่อสาร เช่น vitamin b1 กับ b12
    text = re.sub(
        r"(?<![a-z\d])\d[\d,.\-]*\s*((มก\.?|มล\.?|กรัม|mg|mcg|ml|g|iu|%)(?![a-z]))?(\s*/\s*\d*\s*(ml|มล\.?))?",
        " ", text,
    )
    # ตัดเฉพาะเครื่องหมายคั่น ไม่แยกที่ "และ" เพื่อไม่ให้ชื่อสารขาด
    result = []
    for part in re.split(r"[+,;/]", text):
        words = [w for w in part.split() if w not in FORM_WORDS]
        name = " ".join(words).strip(" .")
        for formula, ingredient in INGREDIENT_ALIASES:
            if name == formula:
                name = ingredient
        if name != "" and name not in result:
            result.append(name)
    return result


def find_duplicates(medicines):
    """คืน list ของ (สารสำคัญ, [ชื่อยา...]) ที่พบในยามากกว่า 1 ตัว"""
    table = {}
    for med in medicines:
        for ingredient in split_ingredients(med[INGREDIENT]):
            table.setdefault(ingredient, [])
            table[ingredient].append(med[NAME])
    return [(ing, names) for ing, names in table.items() if len(names) > 1]


def match_allergies(med, allergies):
    """คืนรายการที่แพ้ซึ่งตรงกับยาตัวนี้ (ตรวจจากชื่อ สารสำคัญ และคำเตือน)"""
    text = med[NAME] + " " + med[INGREDIENT] + " " + med[WARNING]
    found = []
    for allergy in allergies:
        words = ()
        for typed, search_words in ALLERGY_GROUPS:
            if contains_any(allergy, typed):
                words += search_words
        if words == ():
            words = (allergy,)
        if contains_any(text, words):
            found.append(allergy)
    return found


def summarize(medicines):
    """สรุปจำนวนตามหมวดหมู่ วิธีใช้ และความเสี่ยง"""
    categories, routes, risks = {}, {}, {}
    for med in medicines:
        categories[med[CATEGORY]] = categories.get(med[CATEGORY], 0) + 1
        route = classify_route(med)
        routes[route] = routes.get(route, 0) + 1
        for flag in get_risk_flags([med]):
            risks[flag] = risks.get(flag, 0) + 1
    return categories, routes, risks


def add_medicine(medicines, new_data):
    """เพิ่มยาใหม่ ตรวจชื่อซ้ำ สำรองไฟล์เดิม แล้วบันทึก คืนข้อมูลยาที่เพิ่ม"""
    name = new_data[NAME].strip()
    if name == "":
        raise ValueError("กรุณาระบุชื่อยา")
    for med in medicines:
        if med[NAME].lower() == name.lower():
            raise ValueError("มียาชื่อนี้อยู่แล้ว (ลำดับ " + med["ลำดับ"] + ")")
    numbers = [safe_int(m["ลำดับ"]) for m in medicines]
    row = {"ลำดับ": str(max(numbers, default=0) + 1)}
    for col in MEDICINE_COLUMNS[1:]:
        row[col] = new_data.get(col, "").strip()
    row[NAME] = name
    backup_file(MEDICINE_FILE)
    write_csv(MEDICINE_FILE, MEDICINE_COLUMNS, medicines + [row])
    medicines.append(row)
    return row
