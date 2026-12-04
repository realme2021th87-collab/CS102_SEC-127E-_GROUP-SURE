"""main.py - ระบบจัดการยาสามัญประจำบ้านและประวัติการรักษา (Console)
รันด้วย: python3 main.py
"""
import os
import sys
from datetime import datetime

import account
import clinic
import inventory
import medicine
import notifications
import orders
from account import PATIENT, DOCTOR, ALLERGY, HEALTH_SECTIONS, NONE_TEXT
from helpers import (
    AMBER_TEXT, RED_TEXT, TEAL, CancelInput, ask, choose, danger, error, info, menu,
    new_screen, ok, paint, pause, read_date, read_int, read_password, read_text, read_yes_no,
    show_cards, show_header, show_section, show_table, warn,
)
from inventory import CABINET_FILE, SHOPPING_FILE
from medicine import NAME, INGREDIENT, WARNING, USAGE, CATEGORY, MEDICINE_COLUMNS
from storage import StorageError, copy_image, export_text, safe_int

ALL = "ทั้งหมด"


# ==================== ส่วนที่ใช้ร่วมกัน ====================
def run_action(action, *args):
    """เรียกฟังก์ชันของเมนู และจัดการข้อผิดพลาดที่คาดการณ์ได้ในที่เดียว"""
    try:
        return action(*args)
    except CancelInput:
        info("ยกเลิก กลับสู่เมนู")
    except (StorageError, ValueError) as e:
        error(str(e), keep=True)
    return None


def read_checked(prompt, checker):
    """รับข้อความจนกว่า checker จะคืน '' (ถูกต้อง)"""
    while True:
        value = read_text(prompt)
        problem = checker(value)
        if problem == "":
            return value
        error(problem)


def read_new_password():
    while True:
        password = read_password("รหัสผ่านใหม่ (8 ตัวขึ้นไป มีตัวอักษรและตัวเลข)")
        problem = account.check_password(password)
        if problem:
            error(problem)
        elif read_password("ยืนยันรหัสผ่านใหม่") != password:
            error("รหัสผ่านทั้งสองครั้งไม่ตรงกัน")
        else:
            return password


def show_medicine_list(medicines, owned=(), shopping=()):
    rows = []
    for med in medicines:
        status = ""
        if med[NAME] in owned:
            status += "[บ้าน]"
        if med[NAME] in shopping:
            status += "[ซื้อ]"
        rows.append((med["ลำดับ"], med[NAME], medicine.classify_route(med), status))
    show_table(("ลำดับ", "ชื่อยา", "วิธีใช้หลัก", "สถานะ"), (5, 44, 20, 12), rows)


def show_medicine_detail(med):
    show_header(med["ลำดับ"] + ". " + med[NAME])
    show_section("วิธีใช้หลัก")
    print("  " + medicine.classify_route(med))
    for col in MEDICINE_COLUMNS[1:]:
        if col != NAME:
            show_section(col)
            print("  " + (med[col] or "-"))


def pick_medicine(medicines):
    """เลือกยาโดยพิมพ์ลำดับ หรือคำค้นเพื่อดูรายการก่อน"""
    while True:
        value = read_text("พิมพ์ลำดับยา หรือคำค้น (q = ยกเลิก)")
        if value.isdecimal():
            med = medicine.find_by_number(medicines, int(value))
            if med:
                return med
            error("ไม่พบยาลำดับ " + value)
            continue
        found = medicine.search_medicines(medicines, value)
        if found:
            show_medicine_list(found)
        else:
            error("ไม่พบยาที่ตรงกับ '" + value + "'")


def pick_item(items):
    """เลือก 1 รายการจากกล่องยาหรือรายการซื้อ"""
    return items[read_int("เลือกข้อ", 1, len(items)) - 1]


def item_names(filename, email):
    return [i["ชื่อยา"] for i in inventory.load_items(filename, email)]


def warn_allergy(med, email):
    """เตือนถ้ายาตรงกับประวัติแพ้ คืน True ถ้าพบ"""
    found = medicine.match_allergies(med, account.get_health_names(email, ALLERGY))
    if found:
        danger("!! " + med[NAME] + " ตรงกับประวัติแพ้ยา: " + ", ".join(found))
    return len(found) > 0


# ==================== 1. ค้นหาและกรองยา ====================
def search_screen(user, medicines):
    email = user["อีเมล"]
    new_screen()
    show_header("1. ค้นหาและกรองยา", "ค้นได้จากชื่อยา สาร อาการ สรรพคุณ วิธีใช้")
    keyword = read_text("คำค้น (เว้นว่าง = ทั้งหมด)", required=False)
    result = medicine.search_medicines(medicines, keyword)
    if read_yes_no("ต้องการกรองเพิ่มเติมหรือไม่"):
        routes = []
        for med in medicines:
            route = medicine.classify_route(med)
            if route not in routes:
                routes.append(route)
        category = choose("หมวดหมู่", [ALL] + medicine.get_categories(medicines))
        route = choose("วิธีใช้หลัก", [ALL] + routes)
        risk = choose("ข้อควรระวัง", [ALL] + [f[0] for f in medicine.RISK_FLAGS])
        result = medicine.filter_medicines(
            result,
            "" if category == ALL else category,
            "" if route == ALL else route,
            "" if risk == ALL else risk,
        )
    if not result:
        warn("ไม่พบยาที่ตรงเงื่อนไข")
        return
    while True:
        print("\nพบยา " + str(len(result)) + " รายการ")
        show_medicine_list(
            result, item_names(CABINET_FILE, email), item_names(SHOPPING_FILE, email)
        )
        number = read_int("ลำดับยาที่ต้องการดู (0 = กลับ)", 0, 99999)
        if number == 0:
            return
        med = medicine.find_by_number(result, number)
        if med is None:
            error("ไม่มีลำดับนี้ในผลการค้นหา")
            continue
        show_medicine_detail(med)
        warn_allergy(med, email)
        choice = menu("จัดการยานี้", ["+ กล่องยาที่มีในบ้าน", "+ ต้องการซื้อ"])
        if choice in (1, 2):
            filename = CABINET_FILE if choice == 1 else SHOPPING_FILE
            qty = read_int("จำนวนที่เพิ่ม (Enter = 1)", 1, 999, default=1)
            total = inventory.save_item(filename, email, med[NAME], qty, increment=True)
            ok("เพิ่มแล้ว จำนวนล่าสุด " + str(total))


# ==================== 2. รายการยาที่ต้องการจะซื้อ ====================
def show_shopping(items):
    rows = []
    for i, item in enumerate(items, start=1):
        rows.append((i, item["ชื่อยา"], item["จำนวน"], item["หมายเหตุ"] or "-"))
    show_table(("ข้อ", "ชื่อยา", "จำนวน", "หมายเหตุ"), (4, 44, 6, 25), rows)


def add_shopping(user, medicines):
    med = pick_medicine(medicines)
    print("เลือก: " + med[NAME])
    if warn_allergy(med, user["อีเมล"]) and not read_yes_no("ยังต้องการเพิ่มหรือไม่"):
        return
    qty = read_int("จำนวน (Enter = 1)", 1, 999, default=1)
    note = read_text("หมายเหตุ (เว้นว่างได้)", required=False)
    total = inventory.save_item(
        SHOPPING_FILE, user["อีเมล"], med[NAME], qty, increment=True, หมายเหตุ=note
    )
    ok("บันทึกแล้ว จำนวนที่จะซื้อ " + str(total))


def edit_shopping(user, items):
    item = pick_item(items)
    qty = read_int(
        "จำนวนใหม่ (Enter = คงเดิม " + item["จำนวน"] + ")", 1, 999,
        default=max(1, safe_int(item["จำนวน"], 1)),
    )
    note = read_text("หมายเหตุใหม่ (Enter = คงเดิม)", required=False)
    inventory.save_item(SHOPPING_FILE, user["อีเมล"], item["ชื่อยา"], qty, หมายเหตุ=note)
    ok("แก้ไขแล้ว")


def delete_item(user, filename, items):
    name = pick_item(items)["ชื่อยา"]
    if read_yes_no("ยืนยันลบ '" + name + "'"):
        inventory.remove_item(filename, user["อีเมล"], name)
        ok("ลบแล้ว")


def clear_shopping(user):
    if read_yes_no("ยืนยันล้างรายการซื้อทั้งหมด"):
        inventory.clear_items(SHOPPING_FILE, user["อีเมล"])
        ok("ล้างรายการแล้ว")


def make_pharmacy_sheet(user, medicines, items):
    title = read_text(
        "หัวข้อใบรายการ (Enter = ค่าเริ่มต้น)",
        default="ใบรายการยาที่ต้องการจะซื้อ (ยื่นร้านขายยา / เภสัชกร)",
    )
    symptoms = read_text("อาการ / ผู้ใช้งาน (เว้นว่างได้)", required=False)
    health = " | ".join(account.format_health(user["อีเมล"])[:2])
    print("ดึงจากข้อมูลสุขภาพ: " + health)
    extra = read_text("ข้อจำกัดเพิ่มเติม (เว้นว่างได้)", required=False)
    if extra:
        health += " | " + extra
    sheet = inventory.build_pharmacy_sheet(medicines, items, title, symptoms, health)
    print("\n" + sheet)
    filename = "pharmacy_" + datetime.now().strftime("%Y%m%d_%H%M%S") + ".txt"
    ok("บันทึกไฟล์ที่ " + export_text(filename, sheet))


def place_order_screen(user, medicines, items):
    """สั่งซื้อยาทั้งหมดในรายการ แล้วย้ายไปอยู่ในประวัติการสั่งซื้อ"""
    show_shopping(items)
    for item in items:
        med = medicine.find_by_name(medicines, item["ชื่อยา"])
        if med:
            warn_allergy(med, user["อีเมล"])
    if not read_yes_no("ยืนยันสั่งซื้อยาทั้งหมด " + str(len(items)) + " รายการ"):
        return
    health = " | ".join(account.format_health(user["อีเมล"])[:2])
    title = "ใบรายการยาที่ต้องการจะซื้อ (ยื่นร้านขายยา / เภสัชกร)"
    order = orders.place_order(user, medicines, title, "", health, "Console")
    ok("สั่งซื้อยา " + order["รหัสคำสั่งซื้อ"] + " สำเร็จ ดูได้ที่เมนู 6 ประวัติการสั่งซื้อยา")


def shopping_menu(user, medicines):
    while True:
        items = inventory.load_items(SHOPPING_FILE, user["อีเมล"])
        new_screen()
        if items:
            print()
            show_shopping(items)
        choice = menu("2. รายการยาที่ต้องการจะซื้อ (" + str(len(items)) + " รายการ)", [
            "เพิ่มรายการ", "แก้จำนวน/หมายเหตุ", "ลบรายการ", "ล้างทั้งหมด",
            "ออกใบยื่นร้านขายยา (.txt)", "สั่งซื้อยา",
        ])
        if choice == 0:
            return
        if choice == 1:
            run_action(add_shopping, user, medicines)
        elif not items:
            warn("ยังไม่มีรายการยา กรุณาเพิ่มก่อน")
        elif choice == 2:
            run_action(edit_shopping, user, items)
        elif choice == 3:
            run_action(delete_item, user, SHOPPING_FILE, items)
        elif choice == 4:
            run_action(clear_shopping, user)
        elif choice == 5:
            run_action(make_pharmacy_sheet, user, medicines, items)
            pause()
        elif choice == 6:
            run_action(place_order_screen, user, medicines, items)


# ==================== 3. กล่องยาที่มีในบ้าน ====================
def show_cabinet(items):
    rows, colors = [], []
    for i, item in enumerate(items, start=1):
        status = inventory.expiry_status(item["วันหมดอายุ"])
        rows.append((i, item["ชื่อยา"], item["จำนวน"], status))
        if status.startswith("หมดอายุแล้ว"):
            colors.append(RED_TEXT)
        elif status.startswith("ใกล้หมดอายุ"):
            colors.append(AMBER_TEXT)
        else:
            colors.append("")
    show_table(
        ("ข้อ", "ชื่อยา", "จำนวน", "สถานะวันหมดอายุ"), (4, 44, 6, 25), rows, colors
    )


def add_cabinet(user, medicines):
    med = pick_medicine(medicines)
    print("เลือก: " + med[NAME])
    qty = read_int("จำนวนคงเหลือ", 0, 999)
    expiry = read_date("วันหมดอายุ")
    if expiry and inventory.days_left(expiry) < 0:
        danger("ยานี้หมดอายุแล้ว ไม่ควรนำมาใช้")
    note = read_text("ที่เก็บ/หมายเหตุ (เว้นว่างได้)", required=False)
    image = read_text("ตำแหน่งไฟล์รูปยา (เว้นว่างได้)", required=False, max_len=500)
    if image:
        image = copy_image(image, "med" + med["ลำดับ"])
    inventory.save_item(
        CABINET_FILE, user["อีเมล"], med[NAME], qty,
        วันหมดอายุ=expiry, รูปภาพ=image, หมายเหตุ=note,
    )
    ok("บันทึก '" + med[NAME] + "' แล้ว")


def view_cabinet_item(medicines, items):
    item = pick_item(items)
    med = medicine.find_by_name(medicines, item["ชื่อยา"])
    if med:
        show_medicine_detail(med)
    else:
        warn("ไม่พบยานี้ในคลังยา")
    print("จำนวน: " + item["จำนวน"] + " | " + inventory.expiry_status(item["วันหมดอายุ"]))
    print("รูปภาพ: " + (item["รูปภาพ"] or "-") + " | หมายเหตุ: " + (item["หมายเหตุ"] or "-"))


def cabinet_to_shopping(user, items):
    name = pick_item(items)["ชื่อยา"]
    qty = read_int("จำนวนที่จะซื้อ (Enter = 1)", 1, 999, default=1)
    inventory.save_item(SHOPPING_FILE, user["อีเมล"], name, qty, increment=True)
    ok("ส่ง '" + name + "' เข้ารายการซื้อแล้ว")


def missing_screen(user, missing):
    if not missing:
        ok("มียาครบทุกรายการในคลัง")
        return
    category = choose("กรองตามหมวดหมู่", [ALL] + medicine.get_categories(missing))
    if category != ALL:
        missing = medicine.filter_medicines(missing, category=category)
    show_medicine_list(missing, (), item_names(SHOPPING_FILE, user["อีเมล"]))
    number = read_int("ลำดับยาที่ต้องการซื้อ (0 = กลับ)", 0, 99999)
    if number == 0:
        return
    med = medicine.find_by_number(missing, number)
    if med is None:
        error("ไม่มีลำดับนี้ในรายการที่แสดง", keep=True)
        return
    warn_allergy(med, user["อีเมล"])
    inventory.save_item(SHOPPING_FILE, user["อีเมล"], med[NAME], 1, increment=True)
    ok("เพิ่ม '" + med[NAME] + "' ในรายการซื้อแล้ว")


def cabinet_menu(user, medicines):
    while True:
        items = inventory.load_items(CABINET_FILE, user["อีเมล"])
        audit = inventory.audit_cabinet(medicines, items)
        new_screen()
        show_cards([
            ("ในบ้าน", len(items), TEAL),
            ("ยังไม่มี", len(audit["missing"]), AMBER_TEXT),
            ("ใกล้หมดอายุ", len(audit["soon"]), AMBER_TEXT),
            ("หมดอายุแล้ว", len(audit["expired"]), RED_TEXT),
            ("ของหมด", len(audit["empty"]), RED_TEXT),
        ])
        if items:
            print()
            show_cabinet(items)
            print()
        for name in audit["expired"]:
            danger(name + " หมดอายุแล้ว ห้ามใช้", keep=False)
        choice = menu("3. กล่องยาที่มีในบ้าน", [
            "เพิ่ม/อัปเดตยา", "ดูรายละเอียดยา", "นำยาออกจากกล่อง",
            "ส่งเข้ารายการซื้อ (เติมสต็อก)", "ดูยาที่ยังไม่มีในบ้าน",
        ])
        if choice == 0:
            return
        if choice == 1:
            run_action(add_cabinet, user, medicines)
        elif choice == 5:
            run_action(missing_screen, user, audit["missing"])
        elif not items:
            warn("กล่องยายังว่าง กรุณาเพิ่มยาก่อน")
        elif choice == 2:
            run_action(view_cabinet_item, medicines, items)
            pause()
        elif choice == 3:
            run_action(delete_item, user, CABINET_FILE, items)
        elif choice == 4:
            run_action(cabinet_to_shopping, user, items)


# ==================== 4. ตรวจสารซ้ำและคำเตือนรวม ====================
def show_safety_report(selected, email):
    show_header("ผลตรวจยา " + str(len(selected)) + " รายการ")
    duplicates = medicine.find_duplicates(selected)
    if duplicates:
        for ingredient, names in duplicates:
            warn("สารซ้ำ '" + ingredient + "': " + ", ".join(names))
    else:
        ok("ไม่พบสารสำคัญซ้ำ (ตรวจจากข้อมูลในคลังยาเท่านั้น)")
    flags = medicine.get_risk_flags(selected)
    print("ธงความเสี่ยงรวม: " + (", ".join(flags) or "ไม่พบ"))
    for med in selected:
        warn_allergy(med, email)
    show_section("ข้อห้าม / ข้อควรระวังรายตัว")
    for med in selected:
        print("- " + med[NAME] + ": " + (med[WARNING] or "-"))


def pick_many(medicines):
    """เลือกยาหลายตัวด้วยลำดับคั่นด้วยจุลภาค เช่น 5,17,19"""
    value = read_text("ลำดับยาคั่นด้วย , เช่น 17,19,20")
    selected = []
    for part in value.split(","):
        part = part.strip()
        med = medicine.find_by_number(medicines, int(part)) if part.isdecimal() else None
        if med is None:
            warn("ข้าม '" + part + "' เพราะไม่ใช่ลำดับยาที่มี")
        elif med not in selected:
            selected.append(med)
    return selected


def safety_menu(user, medicines):
    email = user["อีเมล"]
    while True:
        new_screen()
        choice = menu("4. ตรวจสารซ้ำ & คำเตือนรวม", [
            "เลือกยาเอง", "ตรวจยาทั้งหมดในกล่องยา", "ตรวจยาทั้งหมดในรายการซื้อ",
        ])
        if choice == 0:
            return
        if choice == 1:
            selected = run_action(pick_many, medicines) or []
        else:
            names = item_names(CABINET_FILE if choice == 2 else SHOPPING_FILE, email)
            selected = [m for m in medicines if m[NAME] in names]
        if len(selected) < 2:
            warn("ต้องมียาอย่างน้อย 2 รายการเพื่อตรวจร่วมกัน")
            continue
        show_safety_report(selected, email)
        pause()


# ==================== 5. สรุปภาพรวม & เพิ่มยา ====================
def show_counts(title, counts):
    show_section(title)
    show_table(("รายการ", "จำนวน"), (54, 6), list(counts.items()))


def summary_screen(user, medicines):
    categories, routes, risks = medicine.summarize(medicines)
    show_header("สรุปภาพรวมคลังยา")
    show_cards([
        ("ยาทั้งหมด", str(len(medicines)) + " รายการ", TEAL),
        ("หมวดหมู่", len(categories), TEAL),
        ("ในบ้าน", len(item_names(CABINET_FILE, user["อีเมล"])), TEAL),
        ("ต้องการซื้อ", len(item_names(SHOPPING_FILE, user["อีเมล"])), AMBER_TEXT),
    ])
    show_counts("จำนวนตามหมวดหมู่", categories)
    show_counts("จำนวนตามวิธีใช้หลัก", routes)
    show_counts("จำนวนตามข้อควรระวัง", risks)


def add_medicine_screen(medicines):
    category = choose("หมวดหมู่", medicine.get_categories(medicines) + ["หมวดใหม่"])
    if category == "หมวดใหม่":
        category = read_text("ชื่อหมวดใหม่ เช่น 17. ยาอื่นๆ")
    new_data = {CATEGORY: category, NAME: read_text("ชื่อยา")}
    if medicine.find_by_name(medicines, new_data[NAME]):
        raise ValueError("มียาชื่อนี้อยู่แล้ว")
    for col in MEDICINE_COLUMNS[3:]:
        required = col in (INGREDIENT, WARNING, USAGE)
        new_data[col] = read_text(
            col + ("" if required else " (เว้นว่างได้)"), required=required, max_len=500
        )
    if read_yes_no("ยืนยันบันทึกยาใหม่"):
        row = medicine.add_medicine(medicines, new_data)
        ok("เพิ่มยาลำดับ " + row["ลำดับ"] + " และสำรองไฟล์เดิมใน backups/ แล้ว")


def summary_menu(user, medicines):
    while True:
        new_screen()
        choice = menu("5. สรุปภาพรวม & เพิ่มยา", ["ดูสรุปภาพรวม", "เพิ่มยาใหม่ลงคลัง"])
        if choice == 0:
            return
        if choice == 1:
            run_action(summary_screen, user, medicines)
            pause()
        else:
            run_action(add_medicine_screen, medicines)


# ==================== ประวัติการรักษา (แพทย์ดู อ่านอย่างเดียว) ====================
def show_visits(visits):
    for i, visit in enumerate(visits, start=1):
        show_section(str(i) + ") " + visit["วันเวลา"] + "  [" + visit["รหัสการรักษา"] + "]")
        print("   แพทย์: " + visit["ชื่อแพทย์"])
        print("   อาการ: " + visit["อาการ"])
        print("   วินิจฉัย: " + visit["คำวินิจฉัย"])
        print("   คำแนะนำ: " + visit["คำแนะนำ"])


def show_visit_drugs(visits):
    all_drugs = clinic.load_drugs()
    for visit in visits:
        drugs = clinic.get_drugs(visit["รหัสการรักษา"], all_drugs)
        show_section(visit["วันเวลา"] + "  [" + visit["รหัสการรักษา"] + "]")
        if not drugs:
            print("   (ไม่มีการจ่ายยา)")
        for drug in drugs:
            print("   - " + drug["ชื่อยา"] + "  จำนวน " + drug["จำนวน"])
            print("     สรรพคุณ: " + drug["สรรพคุณ"])
            print("     วิธีใช้: " + drug["วิธีใช้"])
            print("     คำเตือน: " + drug["คำเตือน"])


def export_visit(email, visits):
    show_visits(visits)
    visit = pick_item(visits)
    drugs = clinic.get_drugs(visit["รหัสการรักษา"], clinic.load_drugs())
    text = clinic.build_summary(visit, drugs, account.format_health(email))
    print("\n" + text)
    ok("บันทึกไฟล์ที่ " + export_text("summary_" + visit["รหัสการรักษา"] + ".txt", text))


def history_menu(email):
    """ประวัติการรักษาของคนไข้ สำหรับแพทย์"""
    while True:
        visits = clinic.get_history(email)
        new_screen()
        tampered = clinic.find_tampered()
        for visit in visits:
            if visit["รหัสการรักษา"] in tampered:
                danger(visit["รหัสการรักษา"] + " ข้อมูลในไฟล์ถูกแก้ไขจากภายนอก ไม่ควรเชื่อถือ", keep=False)
        choice = menu("ประวัติการรักษา (" + str(len(visits)) + " ครั้ง, อ่านอย่างเดียว)", [
            "ประวัติการรักษา (ล่าสุดก่อน)", "รายการยาที่ได้รับ", "ออกใบสรุปผล (.txt)",
        ])
        if choice == 0:
            return
        if not visits:
            warn("ยังไม่มีประวัติการรักษา")
            continue
        if choice == 1:
            show_visits(visits)
        elif choice == 2:
            run_action(show_visit_drugs, visits)
        else:
            run_action(export_visit, email, visits)
        pause()


# ==================== 6. ประวัติการสั่งซื้อยา ====================
def show_orders(history):
    """แสดงประวัติการสั่งซื้อยา (ล่าสุดก่อน)"""
    all_items, tampered = orders.load_order_items(), orders.find_tampered_orders()
    for i, order in enumerate(history, start=1):
        items = orders.get_items(order["รหัสคำสั่งซื้อ"], all_items)
        show_section(str(i) + ") " + order["วันเวลา"] + "  [" + order["รหัสคำสั่งซื้อ"] + "]")
        if order["รหัสคำสั่งซื้อ"] in tampered:
            danger("ข้อมูลในไฟล์ถูกแก้ไขจากภายนอก ไม่ควรเชื่อถือ", keep=False)
        print("   สถานะ: " + order["สถานะ"] + " | " + order["ช่องทาง"] + " | "
              + str(len(items)) + " รายการ (" + str(orders.count_units(items)) + " หน่วย)")
        if order["เวลายกเลิก"]:
            print("   ยกเลิกเมื่อ: " + order["เวลายกเลิก"])
        print("   " + order["หัวข้อ"])
        for item in items:
            print("   - " + item["ชื่อยา"] + " x " + item["จำนวน"]
                  + (" (" + item["หมายเหตุ"] + ")" if item["หมายเหตุ"] else ""))


def orders_menu(email):
    while True:
        new_screen()
        history = orders.get_order_history(email)
        choice = menu("6. ประวัติการสั่งซื้อยา (" + str(len(history)) + " ครั้ง, อ่านอย่างเดียว)", [
            "ดูประวัติ (ล่าสุดก่อน)", "ยกเลิกคำสั่งซื้อ",
        ])
        if choice == 0:
            return
        if not history:
            warn("ยังไม่มีประวัติการสั่งซื้อยา")
            continue
        show_orders(history)
        if choice == 2:
            run_action(cancel_order_screen, email, history)
        pause()


def cancel_order_screen(email, history):
    order_id = pick_item(history)["รหัสคำสั่งซื้อ"]
    if read_yes_no("ยืนยันยกเลิกคำสั่งซื้อ " + order_id):
        orders.cancel_order(email, order_id)
        ok("ยกเลิกคำสั่งซื้อ " + order_id + " แล้ว")


# ==================== 7. ข้อมูลสุขภาพ ====================
def read_health_entries(section):
    """รับข้อมูล 1 ประเภท (ใส่ได้หลายรายการ)"""
    kind, name_prompt, detail_prompt = section
    entries = []
    while True:
        name = read_text(name_prompt)
        if name == NONE_TEXT:
            error("ถ้าไม่มี ให้ตอบ n ในคำถามก่อนหน้า (พิมพ์ q เพื่อยกเลิก)")
            continue
        detail = read_text(detail_prompt) if detail_prompt else ""
        entries.append((kind, name, detail))
        if not read_yes_no("เพิ่มรายการ" + kind + "อีกหรือไม่"):
            return entries


def onboarding_screen(email):
    """แบบฟอร์มสุขภาพครั้งแรก ต้องกรอกครบ 3 ส่วนก่อนเข้าใช้งาน"""
    new_screen()
    show_header("ข้อมูลสุขภาพพื้นฐาน (กรอกครั้งแรก)", "มี 3 ส่วน ตอบ n หากไม่มี")
    while True:
        entries = []
        for step, section in enumerate(HEALTH_SECTIONS, start=1):
            show_section("ส่วนที่ " + str(step) + "/3  " + section[0])
            if read_yes_no("คุณมีประวัติ '" + section[0] + "' หรือไม่"):
                entries += read_health_entries(section)
            else:
                entries.append((section[0], NONE_TEXT, ""))
        show_section("ตรวจทานก่อนบันทึก")
        for kind, name, detail in entries:
            print("  " + kind + ": " + name + (" (" + detail + ")" if detail else ""))
        if read_yes_no("ข้อมูลถูกต้องหรือไม่ (n = กรอกใหม่)"):
            break
    account.save_health(email, entries)
    ok("บันทึกข้อมูลสุขภาพแล้ว")


def health_screen(email):
    new_screen()
    show_header("7. ข้อมูลสุขภาพของฉัน")
    for line in account.format_health(email):
        print("- " + line)
    if read_yes_no("ต้องการเพิ่มข้อมูลหรือไม่"):
        names = [section[0] for section in HEALTH_SECTIONS]
        kind = choose("ประเภท", names)
        section = HEALTH_SECTIONS[names.index(kind)]
        account.save_health(email, read_health_entries(section))
        ok("เพิ่มข้อมูลแล้ว")


# ==================== 8. การแจ้งเตือน ====================
def notifications_screen(user, medicines):
    """แสดงการแจ้งเตือนล่าสุด แล้วบันทึกว่าอ่านแล้ว"""
    email = user["อีเมล"]
    notices = notifications.build_notifications(email, medicines)
    new_screen()
    show_header("8. การแจ้งเตือน", "ยังไม่อ่าน " + str(notifications.count_unread(notices))
                + " จาก " + str(len(notices)) + " รายการ")
    if not notices:
        print("\nไม่มีการแจ้งเตือน")
    colors = {"danger": RED_TEXT, "warn": AMBER_TEXT, "info": TEAL}
    for notice in notices:
        mark = "[ใหม่] " if not notice["read"] else "       "
        print("\n" + mark + paint(notice["title"], colors[notice["level"]])
              + (" (" + notice["time"] + ")" if notice["time"] else ""))
        print("       " + notice["name"] + " - " + notice["detail"])
    notifications.mark_read(email, notices)
    pause()


# ==================== ฝั่งแพทย์ ====================
def pick_patient():
    patients = [u for u in account.load_users() if u["บทบาท"] == PATIENT]
    if not patients:
        raise ValueError("ยังไม่มีคนไข้ในระบบ")
    rows = [(i, p["ชื่อ"], p["อีเมล"]) for i, p in enumerate(patients, start=1)]
    show_table(("ข้อ", "ชื่อคนไข้", "อีเมล"), (4, 28, 34), rows)
    return pick_item(patients)


def show_patient_alert(patient):
    show_header("คนไข้: " + patient["ชื่อ"])
    for line in account.format_health(patient["อีเมล"]):
        print("- " + line)
    allergies = account.get_health_names(patient["อีเมล"], ALLERGY)
    if allergies:
        danger("!! คนไข้แพ้ยา: " + ", ".join(allergies))


def prescribe(patient, medicines):
    """เลือกยาที่สั่งจ่าย ตรวจแพ้ยาและสารซ้ำก่อนเพิ่มทุกครั้ง"""
    drugs, selected = [], []
    while read_yes_no("สั่งจ่ายยา" + ("เพิ่ม" if drugs else "") + "หรือไม่"):
        med = pick_medicine(medicines)
        print("เลือก: " + med[NAME])
        if med in selected:
            error("สั่งยานี้ไปแล้ว")
            continue
        risky = warn_allergy(med, patient["อีเมล"])
        for ingredient, names in medicine.find_duplicates(selected + [med]):
            if med[NAME] in names:
                warn("สารซ้ำ '" + ingredient + "' กับ " + ", ".join(n for n in names if n != med[NAME]))
                risky = True
        print("ข้อควรระวัง: " + med[WARNING])
        if risky and not read_yes_no("ยืนยันสั่งยานี้ทั้งที่มีคำเตือน"):
            continue
        qty = read_int("จำนวน", 1, 999)
        usage = read_text("วิธีใช้ (Enter = ตามคลังยา)", default=med[USAGE] or "ตามฉลาก")
        selected.append(med)
        drugs.append({
            "ชื่อยา": med[NAME], "สรรพคุณ": med["สรรพคุณ"], "วิธีใช้": usage,
            "จำนวน": str(qty), "คำเตือน": med[WARNING],
        })
    return drugs


def treat_screen(doctor, medicines):
    new_screen()
    show_header("ตรวจรักษาและสั่งจ่ายยา", "เลือกคนไข้ > กรอกผลตรวจ > สั่งยา > ยืนยัน | q = ยกเลิก")
    patient = pick_patient()
    show_patient_alert(patient)
    if not account.has_health_profile(patient["อีเมล"]):
        warn("คนไข้ยังกรอกข้อมูลสุขภาพไม่ครบ กรุณาซักประวัติแพ้ยาก่อน")
    symptom = read_text("อาการที่มาพบแพทย์", max_len=500)
    diagnosis = read_text("คำวินิจฉัย", max_len=500)
    advice = read_text("คำแนะนำ", max_len=500)
    drugs = prescribe(patient, medicines)
    show_header("ตรวจทานก่อนบันทึก (บันทึกแล้วแก้ไข/ลบไม่ได้)")
    print("คนไข้: " + patient["ชื่อ"] + "\nอาการ: " + symptom
          + "\nวินิจฉัย: " + diagnosis + "\nคำแนะนำ: " + advice)
    for drug in drugs:
        print("ยา: " + drug["ชื่อยา"] + " x " + drug["จำนวน"])
    if read_yes_no("ยืนยันบันทึก"):
        visit = clinic.save_visit(patient, doctor, symptom, diagnosis, advice, drugs)
        ok("บันทึก " + visit["รหัสการรักษา"] + " เวลา " + visit["วันเวลา"])
    else:
        info("ไม่ได้บันทึก")


def patient_history_screen():
    new_screen()
    patient = pick_patient()
    show_patient_alert(patient)
    pause()
    history_menu(patient["อีเมล"])


def integrity_screen():
    bad = clinic.find_tampered()
    if bad:
        danger("พบข้อมูลถูกแก้ไขจากภายนอก: " + ", ".join(bad))
    else:
        ok("ประวัติทั้ง " + str(len(clinic.load_visits())) + " รายการตรงกับรหัสตรวจสอบ")


def doctor_menu(user, medicines):
    while True:
        new_screen()
        choice = menu("เมนูแพทย์", [
            ("ตรวจรักษาและสั่งจ่ายยา", "บันทึกผลตรวจเข้าบัญชีคนไข้"),
            ("ดูประวัติคนไข้", "ข้อมูลสุขภาพ แพ้ยา และการรักษา"),
            ("ตรวจความถูกต้องของประวัติ", "เช็กว่าไฟล์ถูกแก้ไขหรือไม่"),
        ], "ออกจากระบบ", "เข้าใช้โดย " + user["ชื่อ"])
        if choice == 0:
            return
        if choice == 1:
            run_action(treat_screen, user, medicines)
        elif choice == 2:
            run_action(patient_history_screen)
        else:
            run_action(integrity_screen)


# ==================== ฝั่งคนไข้ ====================
def patient_menu(user, medicines):
    email = user["อีเมล"]
    if not account.has_health_profile(email):
        onboarding_screen(email)
    while True:
        audit = inventory.audit_cabinet(
            medicines, inventory.load_items(CABINET_FILE, email)
        )
        unread = notifications.count_unread(
            notifications.build_notifications(email, medicines)
        )
        new_screen()
        show_cards([
            ("คลังยา", len(medicines), TEAL),
            ("ในบ้าน", len(item_names(CABINET_FILE, email)), TEAL),
            ("ต้องการซื้อ", len(item_names(SHOPPING_FILE, email)), AMBER_TEXT),
            ("ใกล้หมดอายุ", len(audit["soon"]), AMBER_TEXT),
            ("หมดอายุแล้ว", len(audit["expired"]), RED_TEXT),
        ])
        choice = menu("เมนูหลัก", [
            ("ค้นหาและกรองยา", "หายาจากชื่อ อาการ หรือสรรพคุณ"),
            ("รายการยาที่ต้องการจะซื้อ", "จัดรายการและออกใบยื่นร้านขายยา"),
            ("กล่องยาที่มีในบ้าน", "จำนวนและวันหมดอายุ"),
            ("ตรวจสารซ้ำ & คำเตือนรวม", "เช็กก่อนใช้ยาหลายตัวพร้อมกัน"),
            ("สรุปภาพรวม & เพิ่มยา", "สถิติคลังยา"),
            ("ประวัติการสั่งซื้อยา", "ดูสถานะและยกเลิกคำสั่งซื้อ"),
            ("ข้อมูลสุขภาพของฉัน", "โรคประจำตัวและยาที่แพ้"),
            ("การแจ้งเตือน", "ยังไม่อ่าน " + str(unread) + " รายการ"),
        ], "ออกจากระบบ", "เข้าใช้โดย " + user["ชื่อ"])
        if choice == 0:
            return
        if choice == 1:
            run_action(search_screen, user, medicines)
        elif choice == 2:
            run_action(shopping_menu, user, medicines)
        elif choice == 3:
            run_action(cabinet_menu, user, medicines)
        elif choice == 4:
            run_action(safety_menu, user, medicines)
        elif choice == 5:
            run_action(summary_menu, user, medicines)
        elif choice == 6:
            run_action(orders_menu, email)
        elif choice == 7:
            run_action(health_screen, email)
        elif choice == 8:
            run_action(notifications_screen, user, medicines)


# ==================== เข้าสู่ระบบ ====================
def login_screen(role, medicines):
    new_screen()
    show_header("เข้าสู่ระบบ (" + role + ")", "พิมพ์ q เพื่อกลับ")
    if role == DOCTOR:
        print("ใช้บัญชีแพทย์เท่านั้น บัญชีคนไข้ให้กลับไปเลือกเมนู 1")
    else:
        print("ใช้บัญชีคนไข้เท่านั้น บัญชีแพทย์ให้กลับไปเลือกเมนู 2")
    for attempt in range(2, -1, -1):
        # ตรวจรูปแบบอีเมลก่อน การพิมพ์ผิดรูปแบบจึงไม่เสียสิทธิ์ลองรหัสผ่าน
        email = read_checked("อีเมล (เช่น name@example.com)", account.check_email)
        user = account.login(email, read_password("รหัสผ่าน"), role)
        if user:
            ok("ยินดีต้อนรับ " + user["ชื่อ"])
            if role == DOCTOR:
                doctor_menu(user, medicines)
            else:
                patient_menu(user, medicines)
            return
        error("อีเมล รหัสผ่าน หรือประเภทบัญชีไม่ถูกต้อง เหลือ " + str(attempt)
              + " ครั้ง", keep=attempt == 0)
    info("ลืมรหัสผ่านให้เลือกเมนู 4")


def register_screen():
    new_screen()
    show_header("สมัครสมาชิก (คนไข้)", "ขั้นตอน: ชื่อ > อีเมล > เบอร์โทร > รหัสผ่าน | q = ยกเลิก")
    name = read_text("ชื่อ-นามสกุล")
    email = read_checked("อีเมล", account.check_email)
    if account.find_user(email):
        raise ValueError("อีเมลนี้ถูกใช้สมัครแล้ว")
    phone = read_checked("เบอร์โทรศัพท์", account.check_phone)
    account.register(name, email, phone, read_new_password())
    ok("สมัครสำเร็จ กรุณาเข้าสู่ระบบ")


def forgot_screen():
    new_screen()
    show_header("ลืมรหัสผ่าน", "ขั้นตอน: อีเมล > OTP > รหัสผ่านใหม่ | q = ยกเลิก")
    email = read_checked("อีเมล", account.check_email)
    if account.find_user(email) is None:
        raise ValueError("ไม่พบอีเมลนี้ในระบบ")
    otp = account.create_otp()
    print("[จำลองอีเมล] รหัส OTP คือ " + otp[0] + " (ใช้ได้ 5 นาที)")
    for attempt in range(2, -1, -1):
        if account.verify_otp(otp, ask("กรอก OTP: ")):
            account.change_password(email, read_new_password())
            ok("ตั้งรหัสผ่านใหม่แล้ว")
            return
        error("OTP ไม่ถูกต้องหรือหมดเวลา เหลือ " + str(attempt) + " ครั้ง")


def main():
    # ให้ Terminal ของ Windows แสดงภาษาไทยได้
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    try:
        medicines = medicine.load_medicines()
    except StorageError as e:
        error(str(e))
        print("กรุณาวางไฟล์ medicines.csv ไว้ในโฟลเดอร์ data แล้วรันใหม่")
        return
    os.system("")  # เปิดการแสดงสีใน Terminal ของ Windows
    try:
        while True:
            new_screen()
            print("ข้อมูลนี้ใช้ประกอบความรู้เท่านั้น ควรอ่านฉลากและปรึกษาแพทย์/เภสัชกรก่อนใช้ยา")
            print("พิมพ์ q ในช่องกรอกข้อมูลเพื่อยกเลิกได้ทุกเมื่อ")
            choice = menu("ระบบจัดการยาสามัญประจำบ้านและประวัติการรักษา", [
                ("เข้าสู่ระบบ (คนไข้)", "สำหรับบัญชีที่สมัครเอง"),
                ("เข้าสู่ระบบ (แพทย์)", "สำหรับบัญชีแพทย์"),
                ("สมัครสมาชิกใหม่", "เริ่มใช้งานครั้งแรก เลือกข้อนี้"),
                ("ลืมรหัสผ่าน", "ตั้งรหัสใหม่ด้วย OTP"),
            ], "ออกจากโปรแกรม", "Household Medicine Manager | CS102")
            if choice == 0:
                break
            if choice == 1:
                run_action(login_screen, PATIENT, medicines)
            elif choice == 2:
                run_action(login_screen, DOCTOR, medicines)
            elif choice == 3:
                run_action(register_screen)
            else:
                run_action(forgot_screen)
    except (KeyboardInterrupt, EOFError):
        print()
    print("จบการทำงาน ขอบคุณที่ใช้บริการ")


if __name__ == "__main__":
    main()
