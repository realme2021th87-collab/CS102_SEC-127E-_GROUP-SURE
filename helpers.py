"""helpers.py - แสดงผลบนหน้าจอ และรับ/ตรวจสอบข้อมูลที่ผู้ใช้ป้อน"""
import os
import sys
import unicodedata
from datetime import date
from getpass import getpass

WIDTH = 88
CANCEL_WORD = "q"


class CancelInput(Exception):
    """เกิดเมื่อผู้ใช้พิมพ์ q เพื่อยกเลิกและกลับเมนู"""


# ---------- สี (รหัส ANSI 256 สี ตามโทนของโครงงาน) ----------
RESET = "\033[0m"
FILL = "\033[K"
HEADER = "\033[48;5;23;38;5;231;1m"   # พื้นเขียวอมฟ้าเข้ม ตัวขาว
HEADER_SUB = "\033[48;5;23;38;5;152m"
PILL = "\033[48;5;30;38;5;231;1m"     # ปุ่มเลขเมนู
PILL_EXIT = "\033[48;5;240;38;5;231m"
TEAL = "\033[38;5;30;1m"
GREEN = "\033[48;5;29;38;5;231;1m"
AMBER = "\033[48;5;214;38;5;16;1m"
RED = "\033[48;5;160;38;5;231;1m"
AMBER_TEXT = "\033[38;5;172;1m"
RED_TEXT = "\033[38;5;160;1m"
DIM = "\033[38;5;244m"

# ข้อความแจ้งผลที่ต้องแสดงซ้ำหลังล้างหน้าจอ เพื่อไม่ให้ผู้ใช้พลาด
pending_messages = []


def use_color():
    """ใช้สีเฉพาะเมื่อแสดงบน Terminal จริง (ไม่ใช่การบันทึกลงไฟล์)"""
    return sys.stdout.isatty() and "NO_COLOR" not in os.environ


def paint(text, color):
    if color == "" or not use_color():
        return text
    return color + text + RESET


# ---------- แสดงผล ----------
def text_width(text):
    """ความกว้างจริงบนจอ (สระบน/ล่างและวรรณยุกต์ไทยไม่กินช่อง)"""
    return sum(1 for ch in text if unicodedata.category(ch) not in ("Mn", "Me"))


def pad(text, width):
    """เติมช่องว่างหรือตัดข้อความให้กว้างเท่ากับ width"""
    text = str(text)
    if text_width(text) > width:
        while text_width(text) > width - 2:
            text = text[:-1]
        text += ".."
    return text + " " * (width - text_width(text))


def new_screen():
    """เริ่มหน้าจอใหม่ แล้วแสดงข้อความแจ้งผลล่าสุดด้านบน"""
    if use_color():
        print("\033[2J\033[H", end="")
        for message in pending_messages:
            print(message)
    pending_messages.clear()


def show_header(title, subtitle=""):
    print()
    if use_color():
        # FILL = ระบายสีพื้นต่อจนสุดบรรทัด ขอบขวาจึงตรงกันเสมอ
        print(paint(FILL, HEADER))
        print(paint("   " + title + FILL, HEADER))
        print(paint("   " + subtitle + FILL, HEADER_SUB))
    else:
        print("=" * WIDTH)
        print("  " + title)
        if subtitle:
            print("  " + subtitle)
        print("=" * WIDTH)


def show_cards(cards):
    """การ์ดสรุป cards = list ของ (ชื่อ, ตัวเลข, สี) เรียงแนวนอน"""
    width = WIDTH // len(cards)
    print()
    for row in (0, 1):
        line = ""
        for label, number, color in cards:
            text = label if row == 0 else str(number)
            style = DIM if row == 0 else color
            line += paint("\u258c", color) + paint(pad(" " + text, width - 1), style)
        print(line)


def show_section(title):
    print("\n" + paint("\u258c " + title, TEAL))


def show_table(headers, widths, rows, colors=()):
    """แสดงตาราง colors = สีของแต่ละแถว (ไม่ใส่ก็ได้)"""
    line = " \u2502 ".join(pad(h, w) for h, w in zip(headers, widths))
    print(paint(line, TEAL))
    print(paint("\u2500\u253c\u2500".join("\u2500" * w for w in widths), DIM))
    for i, row in enumerate(rows):
        line = " \u2502 ".join(pad(c, w) for c, w in zip(row, widths))
        print(paint(line, colors[i] if i < len(colors) else ""))


def show_message(label, color, message, keep):
    line = paint("[" + label + "]", color) + " " + message
    print(line)
    if keep:
        pending_messages.append(line)


def ok(message):
    show_message("สำเร็จ", GREEN, message, True)


def warn(message):
    show_message("เตือน", AMBER, message, True)


def danger(message, keep=True):
    """คำเตือนร้ายแรง เช่น แพ้ยา หรือยาหมดอายุ"""
    show_message("อันตราย", RED, message, keep)


def error(message, keep=False):
    """keep=True เมื่อกำลังจะกลับไปหน้าเมนู ข้อความจะได้ไม่หาย"""
    show_message("ผิดพลาด", RED, message, keep)


def info(message):
    show_message("แจ้ง", PILL, message, True)


# ---------- รับข้อมูล ----------
def ask(prompt):
    """รับข้อความ 1 บรรทัด ถ้าพิมพ์ q จะยกเลิก"""
    value = input(paint("\u276f ", TEAL) + prompt).strip()
    if value.lower() == CANCEL_WORD:
        raise CancelInput
    return value


def read_text(prompt, required=True, default="", max_len=200):
    while True:
        value = ask(prompt + ": ")
        if value == "":
            value = default
        if required and value == "":
            error("ห้ามเว้นว่าง (พิมพ์ q เพื่อยกเลิก)")
        elif len(value) > max_len:
            error("ยาวเกิน " + str(max_len) + " ตัวอักษร")
        else:
            return value


def read_int(prompt, low, high, default=None):
    while True:
        value = ask(prompt + " (" + str(low) + "-" + str(high) + "): ")
        if value == "" and default is not None:
            return default
        try:
            number = int(value)
        except ValueError:
            error("กรุณากรอกเป็นตัวเลขจำนวนเต็ม")
            continue
        if low <= number <= high:
            return number
        error("ต้องอยู่ระหว่าง " + str(low) + " ถึง " + str(high))


def read_yes_no(prompt):
    while True:
        value = ask(prompt + " (y/n): ").lower()
        if value in ("y", "yes", "ใช่"):
            return True
        if value in ("n", "no", "ไม่"):
            return False
        error("กรุณาตอบ y หรือ n")


def parse_date(text):
    """แปลง YYYY-MM-DD เป็น date รองรับปี พ.ศ. ถ้าผิดรูปแบบเกิด ValueError"""
    parts = text.split("-")
    if len(parts) != 3 or len(parts[0]) != 4:
        raise ValueError("date format")
    year, month, day = int(parts[0]), int(parts[1]), int(parts[2])
    if year >= 2400:
        year -= 543
    return date(year, month, day)


def read_date(prompt):
    """รับวันที่ คืนข้อความ YYYY-MM-DD (ค.ศ.) หรือ '' ถ้าเว้นว่าง"""
    while True:
        value = ask(prompt + " (ปปปป-ดด-วว เช่น 2027-06-30, เว้นว่างได้): ")
        if value == "":
            return ""
        try:
            return parse_date(value).isoformat()
        except ValueError:
            error("วันที่ไม่ถูกต้อง ตัวอย่างที่ถูก: 2027-06-30 หรือ 2570-06-30")


def read_password(prompt):
    """รับรหัสผ่านโดยไม่แสดงตัวอักษร และตัดช่องว่างที่ติดมาตอนวาง"""
    value = getpass(paint("\u276f ", TEAL) + prompt + " (ตัวอักษรจะไม่แสดง): ")
    value = value.strip()
    if value.lower() == CANCEL_WORD:
        raise CancelInput
    return value


def choose(title, options):
    """แสดงตัวเลือกเป็นเลขข้อ คืนค่าที่เลือก"""
    show_section(title)
    for i, option in enumerate(options, start=1):
        print("  " + paint(str(i).rjust(2), TEAL) + "  " + option)
    return options[read_int("เลือกข้อ", 1, len(options)) - 1]


def menu(title, items, exit_label="กลับ", subtitle=""):
    """แสดงเมนู คืนเลขข้อที่เลือก (0 = กลับ) พิมพ์ q ก็ถือว่ากลับ
    items เป็นข้อความ หรือ tuple (ชื่อเมนู, คำอธิบาย)"""
    show_header(title, subtitle)
    print()
    for i, item in enumerate(items, start=1):
        label, hint = item if isinstance(item, tuple) else (item, "")
        if hint:
            label = pad(label, 34) + paint(hint, DIM)
        print("  " + paint("[" + str(i) + "]", PILL) + " " + label)
    print("  " + paint("[0]", PILL_EXIT) + " " + exit_label)
    print(paint("\u2500" * WIDTH, DIM))
    try:
        return read_int("เลือกเมนู", 0, len(items))
    except CancelInput:
        return 0


def pause():
    input(paint("\nกด Enter เพื่อไปต่อ...", DIM))
    pending_messages.clear()
