// i18n.js - สลับภาษาไทย/อังกฤษ โดยแปลข้อความที่แสดงบนหน้าจอ (ข้อมูลที่บันทึกยังเป็นภาษาไทย)
"use strict";
const UI_EN = {
  // หัวหน้าจอและเมนู
  "ระบบจัดการและตรวจสอบยาสามัญประจำบ้าน": "Household Medicine Checker",
  "ค้นหา # รายการยา แยกจัดการกล่องยาที่มีในบ้าน กับรายการยาที่ต้องการจะซื้อ (ใบยื่นร้านขายยา)": "Search # medicines; manage your home cabinet and shopping list (pharmacy sheet) separately",
  "1. ค้นหาและกรองยา": "1. Search & filter", "2. รายการยาที่ต้องการจะซื้อ": "2. Shopping list", "3. กล่องยาที่มีในบ้าน": "3. Home cabinet", "4. ตรวจสารซ้ำ & คำเตือนรวม": "4. Duplicates & warnings", "5. สรุปภาพรวม & เพิ่มยา": "5. Overview & add",
  "ประวัติการรักษา": "Treatment history", "ประวัติ": "History", "ออก": "Log out", "ออกจากระบบ": "Log out", "คลังยา": "Catalogue", "ในบ้าน": "At home", "ต้องการซื้อ": "To buy", "ภาษา": "Language",
  "หน้าหลัก": "Home", "ค้นหายา": "Search medicines", "รายการซื้อ": "Shopping list", "กล่องยา": "Cabinet", "ตรวจสารซ้ำ": "Duplicates", "ภาพรวม": "Overview", "สุขภาพ": "Health", "โปรไฟล์": "Profile", "ตรวจรักษา": "Consultation", "การแจ้งเตือน": "Notifications", "ค้นหายา อาการ หรือสรรพคุณ...": "Search medicine, symptom or use...",
  "ดูแลสุขภาพของคุณ": "Care for your health,", "ได้ง่ายขึ้นในทุกวัน ♡": "made easier every day ♡", "จัดการยา ตรวจสารซ้ำ และสั่งซื้อยา ได้ครบในที่เดียว": "Manage medicines, check duplicates and place orders in one place", "เริ่มใช้งาน": "Get started", "สรุปกล่องยาวันนี้": "Cabinet today", "ไม่มียาหมดอายุ": "Nothing expired", "มียาหมดอายุ": "Some have expired", "ไม่มียาใกล้หมดอายุ": "Nothing expiring soon", "มียาใกล้หมดอายุ": "Some expire soon", "จำนวนยายังพอ": "Stock is fine", "มียาที่หมดแล้ว": "Some are out of stock", "พร้อมใช้ # จาก # รายการ": "# of # ready to use", "ยาหมด ควรซื้อเพิ่ม": "Out of stock; buy more", "เมนูด่วน": "Quick menu", "ยาหมดอายุ": "Expiry",
  // การแจ้งเตือน
  "ไม่มีการแจ้งเตือน": "No notifications", "ยาตรงกับประวัติแพ้ยา": "Medicine matches your allergy", "ยาหมดอายุแล้ว ห้ามใช้": "Expired medicine - do not use", "ยาใกล้หมดอายุ": "Medicine expiring soon", "ยกเลิกคำสั่งซื้อแล้ว": "Order cancelled", "สั่งซื้อยาสำเร็จ": "Order placed", "# รายการ": "# items", "จำนวนคงเหลือ #": "# left",
  // บัญชี
  "เข้าสู่ระบบ": "Log in", "คนไข้": "Patient", "แพทย์": "Doctor", "อีเมล": "Email", "รหัสผ่าน": "Password", "ลืมรหัสผ่าน?": "Forgot password?", "ลืมรหัสผ่าน": "Forgot password", "สมัครสมาชิกใหม่": "Create an account", "สมัครสมาชิก (คนไข้)": "Create an account (patient)", "สมัครสมาชิก": "Sign up",
  "แสดงรหัสผ่าน": "Show password", "ซ่อนรหัสผ่าน": "Hide password", "ชื่อ-นามสกุล": "Full name", "เบอร์โทรศัพท์": "Phone number", "รหัสผ่าน (8 ตัวขึ้นไป มีตัวอักษรและตัวเลข)": "Password (8+ characters, letters and numbers)", "ยืนยันรหัสผ่าน": "Confirm password", "กลับหน้าเข้าสู่ระบบ": "Back to log in",
  "กรอกอีเมลเพื่อรับรหัส OTP": "Enter your email to get an OTP code", "ขอรหัส OTP": "Get OTP code", "ตั้งรหัสผ่านใหม่": "Set a new password", "จำลองอีเมล: รหัส OTP คือ": "Simulated email: your OTP code is", "(ใช้ได้ 5 นาที)": "(valid for 5 minutes)", "รหัส OTP": "OTP code", "รหัสผ่านใหม่": "New password", "ยืนยันรหัสผ่านใหม่": "Confirm new password", "บันทึกรหัสผ่านใหม่": "Save new password",
  "ข้อมูลใช้ประกอบความรู้เท่านั้น ควรปรึกษาแพทย์/เภสัชกรก่อนใช้ยา": "For information only. Consult a doctor or pharmacist before using any medicine.",
  // สุขภาพ
  "ข้อมูลสุขภาพพื้นฐาน": "Basic health information", "กรอกครั้งแรก 3 ส่วน ใช้แสดงเตือนแพทย์ทุกครั้งที่ตรวจ": "3 sections, filled in once; shown to the doctor at every visit", "โรคประจำตัว": "Chronic conditions", "แพ้ยา": "Drug allergies", "เจ็บป่วยร้ายแรง/ผ่าตัด": "Serious illness/surgery", "ไม่มีโรคประจำตัว": "No chronic conditions", "ไม่มีประวัติการแพ้ยา": "No drug allergies", "ไม่เคยป่วยร้ายแรง": "No serious illness",
  "ชื่อโรคประจำตัว": "Condition", "ชื่อยาที่แพ้": "Medicine you are allergic to", "อาการเมื่อแพ้": "Reaction", "โรค/อาการ/การผ่าตัด": "Illness/symptoms/surgery", "รักษามานานประมาณเท่าไหร่": "Approximate treatment duration", "+ เพิ่มอีกรายการ": "+ Add another", "เพิ่มอีกรายการ": "Add another", "บันทึกข้อมูลสุขภาพและเข้าสู่ระบบ": "Save health information and continue", "ไม่มี": "None", "ยังไม่ได้กรอก": "Not filled in",
  "ข้อมูลสุขภาพ": "Health information", "เพิ่มข้อมูลสุขภาพ": "Add health information", "ประเภท": "Type", "-- เลือกประเภท --": "-- Choose a type --", "ชื่อโรค / ยาที่แพ้ / อาการ": "Condition / medicine / illness", "อาการแพ้ / ระยะเวลารักษา": "Reaction / treatment duration", "จำเป็นสำหรับแพ้ยาและเจ็บป่วยร้ายแรง": "Required for allergies and serious illness", "บันทึก": "Save",
  // ค้นหา
  "ค้นหาและกรองยา": "Search & filter medicines", "ค้นจากชื่อยา สารสำคัญ อาการ สรรพคุณ หรือวิธีใช้": "Search by name, ingredient, symptom, use or directions", "คำค้น": "Keyword", "เช่น พาราเซตามอล, ท้องอืด": "e.g. paracetamol, bloating", "หมวดหมู่": "Category", "วิธีใช้": "Directions", "ข้อควรระวัง": "Precautions", "ทั้งหมด": "All", "พบยาทั้งหมด": "Found", "รายการ": "items", "ไม่พบยาที่ตรงเงื่อนไข": "No matching medicines", "จะซื้อ #": "To buy #", "ในบ้าน #": "At home #", "สารสำคัญ": "Active ingredient", "สรรพคุณ": "Used for", "วิธีการใช้งาน": "Directions", "ช่วงเวลาที่ควรกิน": "When to use", "ข้อห้าม / ข้อควรระวัง": "Contraindications / precautions", "ตรงกับประวัติแพ้ยาของคุณ": "Matches your drug allergy", "กล่องยาที่มีในบ้าน": "Home cabinet", "ซื้อเพิ่มเข้าใบยื่นร้านขายยา": "Add to shopping list", "+ ต้องการซื้อ": "+ To buy",
  "ชื่อยา": "Medicine name", "ชื่อสารสำคัญ/ชื่อวิทยาศาสตร์": "Active ingredient/scientific name", "อาการเบื้องต้นที่พบ": "Initial symptoms", "ใช้เมื่อมีอาการ": "Use when you have",
  "ตา (หยอด/ล้าง)": "Eye (drops/wash)", "ทวารหนัก (เหน็บ/สวน)": "Rectal (suppository/enema)", "แปะภายนอก": "External patch", "ช่องปาก/ลำคอ": "Mouth/throat", "รับประทาน": "Oral", "สูดดม": "Inhaled", "ทา/ใช้ภายนอก": "Topical/external", "ไม่ระบุ": "Not specified",
  "ง่วงซึม / งดขับขี่": "Drowsiness / no driving", "ห้ามใช้ร่วมกับแอลกอฮอล์": "Do not use with alcohol", "ระวังเรื่องโรคไต": "Kidney disease caution", "ระวังเรื่องโรคตับ": "Liver disease caution", "สตรีมีครรภ์ / เด็กเล็ก": "Pregnancy / young children", "ความดัน / จำกัดโซเดียม": "Blood pressure / low sodium", "เบาหวาน / น้ำตาล": "Diabetes / sugar", "กลุ่มซัลฟา": "Sulfa group", "กลุ่มไอโอดีน": "Iodine group",
  // รายการซื้อ
  "รายการยาที่ต้องการจะซื้อ (สำหรับยื่นให้ร้านขายยา / เภสัชกรดู)": "Shopping list (to show the pharmacy / pharmacist)", "แยกอิสระจากกล่องยาที่มีในบ้าน คุณสามารถกด \"+ ต้องการซื้อ\" จากหน้าค้นหายา หรือเลือกเพิ่มรายการยาที่ต้องการซื้อได้ที่นี่": "Separate from your home cabinet. Press \"+ To buy\" on the search page, or add medicines here", "พิมพ์ / บันทึก PDF ใบยื่นร้านขายยา": "Print / save PDF pharmacy sheet", "คัดลอกข้อความส่งแชต": "Copy text for chat", "ดาวน์โหลดไฟล์ .txt": "Download .txt", "เลือกเพิ่มรายการยาเข้า \"รายการที่ต้องการจะซื้อ\" โดยตรง (# รายการ)": "Add directly to the shopping list (# medicines)", "เลือกยา": "Choose a medicine", "จำนวน": "Quantity", "หมายเหตุ": "Note", "หมายเหตุรายตัว เช่น แบบแผง / สำหรับเด็ก": "Note, e.g. blister pack / for children", "+ เพิ่มรายการซื้อ": "+ Add to list", "รายการยาที่ต้องการจะซื้อทั้งหมด (# รายการ)": "All medicines to buy (# items)", "ล้างรายการซื้อทั้งหมด": "Clear the whole list", "ยังไม่มีรายการยาที่ต้องการซื้อ": "Nothing on the shopping list yet", "ในบ้านมีอยู่ #": "# at home", "หมายเหตุรายตัว...": "Note...", "ลดจำนวน": "Decrease", "เพิ่มจำนวน": "Increase", "ลบ": "Remove",
  "หัวข้อใบรายการ / ชื่อผู้ซื้อหรือครอบครัว": "Sheet title / buyer or family name", "อาการเบื้องต้น / ผู้ใช้งาน (เช่น ผู้ใหญ่ เด็กเล็ก ผู้สูงอายุ)": "Symptoms / who it is for (e.g. adult, child, elderly)", "ตัวอย่าง: ซื้อติดบ้านสำหรับผู้ใหญ่และเด็กอายุ 8 ปี / มีอาการคัดจมูกและปวดเมื่อย": "Example: for an adult and an 8-year-old / nasal congestion and aches", "ประวัติแพ้ยา / โรคประจำตัว / ข้อจำกัดเพิ่มเติม (สำคัญสำหรับเภสัชกร)": "Allergies / conditions / other limits (important for the pharmacist)", "ใบรายการยาที่ต้องการซื้อ (ยื่นร้านขายยา / เภสัชกร)": "Medicines to buy (for the pharmacy / pharmacist)", "วันที่ออกเอกสาร": "Issued", "จำนวนที่ต้องการซื้อ: # รายการ (# หน่วย)": "To buy: # items (# units)", "โปรดตรวจสอบขนาดยาและข้อควรระวังกับเภสัชกร": "Please check doses and precautions with the pharmacist", "อาการเบื้องต้น / ผู้ใช้งาน": "Symptoms / who it is for", "ประวัติแพ้ยา / โรคประจำตัว / ข้อจำกัด": "Allergies / conditions / limits", "ชื่อยา / สารสำคัญ": "Medicine / ingredient", "(ยังไม่มีรายการยา)": "(No medicines yet)", "กรุณาให้เภสัชกรตรวจสอบข้อบ่งใช้ ขนาดยา และข้อห้ามก่อนจ่ายยา": "Pharmacist: please check indications, doses and contraindications before dispensing",
  "วันที่ออกรายการ": "Issued", "อาการ / ผู้ใช้งาน": "Symptoms / who it is for", "ประวัติแพ้ยา / โรคประจำตัว": "Allergies / conditions",
  // กล่องยา
  "ยาที่มีในบ้าน": "Medicines at home", "รายการที่บันทึกไว้": "items recorded", "ยาที่ยังไม่มีในบ้าน": "Not at home yet", "เทียบกับคลัง # รายการ": "out of # in the catalogue", "ใกล้หมดอายุ (≤30 วัน)": "Expiring soon (≤30 days)", "ควรเตรียมเปลี่ยนใหม่": "prepare to replace", "หมดอายุแล้ว": "Expired", "ห้ามนำมารับประทาน/ใช้": "do not take/use", "บันทึกหรืออัปเดตยาที่มีในบ้านพร้อมรูปภาพยาหรือกล่องยา": "Record or update a medicine at home, with a photo", "เลือกชื่อยาจากคลัง # รายการ ระบุจำนวน วันหมดอายุ และอัปโหลดรูปถ่ายแผงยาหรือกล่องยาจริง": "Choose from # medicines, set quantity and expiry date, and upload a photo of the pack", "ไปหน้ารายการยาที่ต้องการจะซื้อ": "Go to the shopping list", "เลือกชื่อยาจากฐานข้อมูล": "Choose a medicine", "จำนวนคงเหลือ": "Quantity left", "วันหมดอายุ": "Expiry date", "ตำแหน่งเก็บ / หมายเหตุ": "Location / note", "เช่น ชั้นบนตู้ยา, เหลือ 1 แผง": "e.g. top shelf, 1 strip left", "อัปโหลดรูปภาพยาหรือกล่องยา (รองรับ PNG, JPG, WEBP ไม่เกิน 5 MB)": "Upload a photo (PNG, JPG, WEBP, up to 5 MB)", "บันทึกลงกล่องยาในบ้าน": "Save to home cabinet", "ยาที่มีในบ้านแล้ว (#)": "At home (#)", "ยาที่ยังไม่มีในบ้าน (#)": "Not at home (#)", "ยังไม่มียาในกล่อง": "The cabinet is empty", "ยังไม่ระบุวันหมดอายุ": "No expiry date", "ไม่ระบุวันหมดอายุ": "No expiry date", "หมดอายุแล้ว # วัน": "Expired # days ago", "ใกล้หมดอายุ เหลือ # วัน": "Expiring soon, # days left", "ปกติ เหลือ # วัน": "OK, # days left", "ไม่มีรูปภาพยา/กล่องยา": "No photo", "ไม่พบในคลัง": "Not in catalogue", "คงเหลือ": "Left", "นำออกจากกล่องยาในบ้าน": "Remove from cabinet", "กรองตามหมวดหมู่": "Filter by category",
  // ตรวจสารซ้ำ
  "ตรวจสารซ้ำ & คำเตือนรวม": "Duplicates & combined warnings", "เลือกยาอย่างน้อย 2 รายการเพื่อตรวจก่อนใช้ร่วมกัน": "Choose at least 2 medicines to check before using together", "เลือกจากกล่องยา": "From cabinet", "เลือกจากรายการซื้อ": "From shopping list", "ล้างที่เลือก": "Clear", "ตรวจยาที่เลือก": "Check selected", "ผลการตรวจ": "Results", "ไม่พบสารสำคัญซ้ำ (ตรวจจากข้อมูลในคลังยาเท่านั้น)": "No duplicate ingredients (checked against catalogue data only)", "ความเสี่ยงรวม": "Combined risks", "ไม่พบ": "None found",
  // สรุป
  "จำนวนยาทั้งหมด": "Total medicines", "รายการในคลัง": "in the catalogue", "จำนวนหมวดหมู่": "Categories", "ยาในกล่องยาบ้าน": "In home cabinet", "รายการยาที่จะซื้อ": "To buy", "จำนวนตามหมวดหมู่": "By category", "จำนวนตามวิธีใช้หลัก": "By route", "จำนวนตามข้อควรระวัง": "By precaution", "เพิ่มยาใหม่ลงคลัง": "Add a new medicine", "ระบบสำรองไฟล์เดิมใน backups/ ก่อนบันทึก": "The old file is backed up to backups/ first", "บันทึกยาใหม่": "Save medicine",
  // ประวัติ
  "รายการยาที่ได้รับ": "Medicines received", "อ่านอย่างเดียว": "Read only", "ข้อมูลในไฟล์ถูกแก้ไขจากภายนอก ไม่ควรเชื่อถือ": "This record was changed outside the app; do not rely on it", "ข้อมูลถูกแก้ไขจากภายนอก ไม่ควรเชื่อถือ": "This record was changed outside the app; do not rely on it", "แพทย์ผู้ตรวจ": "Doctor", "อาการที่มาพบแพทย์": "Presenting symptoms", "คำวินิจฉัย": "Diagnosis", "คำแนะนำ": "Advice", "(ไม่มีการจ่ายยา)": "(No medicines prescribed)", "ไม่มีการจ่ายยา": "No medicines prescribed", "ยังไม่มีประวัติการรักษา": "No treatment history yet", "คำเตือน": "Warning", "จำนวน #": "Qty #", "พิมพ์ / บันทึก PDF": "Print / save PDF", "ปิด": "Close", "ใบสรุปผลการรักษาและรายการยา": "Treatment summary and prescription", "เลขที่ T# ·": "No. T# ·", "อาการ": "Symptoms", "เอกสารจากโครงงานการศึกษา ไม่ใช่ใบสั่งยาจริง": "Student project document; not a real prescription", "รายการยา": "Medicines",
  // ประวัติการสั่งซื้อ
  "เรียงจากล่าสุดไปเก่าสุด บันทึกเมื่อกดสั่งซื้อยา แก้ไขไม่ได้ แต่ยกเลิกได้": "Newest first. Saved when you place an order; can be cancelled but not edited", "ประวัติการสั่งซื้อยา": "Order history", "ยังไม่มีประวัติการสั่งซื้อยา": "No orders yet", "สำเร็จ": "Completed", "สั่งซื้อยา": "Place order", "ยกเลิกคำสั่งซื้อ": "Cancel order", "ยกเลิกแล้ว": "Cancelled", "ยกเลิกเมื่อ": "Cancelled on", "แอป": "App", "ยืนยันสั่งซื้อยาทั้งหมด # รายการหรือไม่": "Place an order for all # items?", "คำสั่งซื้อนี้ยกเลิกไปแล้ว": "This order is already cancelled", "พิมพ์ / PDF": "Print / PDF", "ดาวน์โหลด .txt": "Download .txt", "# รายการ (# หน่วย)": "# items (# units)", "ยังไม่มีรายการยา กรุณาเพิ่มก่อน": "The list is empty. Add a medicine first", "ไม่พบคำสั่งซื้อนี้": "Order not found", "ช่องทางไม่ถูกต้อง": "Invalid channel", "ชื่อผู้สั่ง": "Ordered by", "สถานะ": "Status", "หัวข้อ": "Title", "ใบรายการยาที่ต้องการจะซื้อ (ยื่นร้านขายยา / เภสัชกร)": "Medicines to buy (for the pharmacy / pharmacist)",
  // แพทย์
  "ตรวจรักษาและสั่งจ่ายยา": "Examine and prescribe", "เลือกคนไข้ ดูประวัติแพ้ยา บันทึกผลตรวจ และสั่งยา": "Choose a patient, review allergies, record findings and prescribe", "ประวัติ # รายการถูกต้อง": "# records verified", "ข้อมูลถูกแก้ไข": "Records changed", "เลือกคนไข้": "Choose a patient", "-- เลือกคนไข้ --": "-- Choose a patient --", "ข้อมูลคนไข้": "Patient", "คนไข้แพ้ยา": "Patient is allergic to", "คนไข้ยังกรอกข้อมูลสุขภาพไม่ครบ กรุณาซักประวัติแพ้ยาก่อน": "Health information is incomplete; ask about allergies first", "บันทึกผลการตรวจ": "Record findings", "สั่งจ่ายยา": "Prescription", "+ เพิ่มยา": "+ Add medicine", "ยังไม่ได้สั่งยา": "No medicines prescribed yet", "ยืนยันสั่งยาทั้งที่มีคำเตือนแพ้ยาหรือสารซ้ำ": "Confirm prescribing despite the allergy or duplicate warning", "บันทึกแล้วแก้ไข/ลบไม่ได้": "Cannot be edited or deleted once saved", "บันทึกเข้าบัญชีคนไข้": "Save to patient record", "ประวัติของคนไข้": "Patient history",
  // ข้อความแจ้งผล
  "ติดต่อโปรแกรมไม่ได้ ตรวจว่า web_app.py ยังรันอยู่": "Cannot reach the app. Check that web_app.py is still running", "เกิดข้อผิดพลาด": "Something went wrong", "จำนวนต้องอย่างน้อย 1 ถ้าไม่ต้องการให้กดลบ": "Quantity must be at least 1. Press Remove to delete it", "ล้างรายการซื้อทั้งหมดหรือไม่": "Clear the whole shopping list?", "คัดลอกข้อความแล้ว": "Text copied", "สั่งยานี้ไปแล้ว": "Already prescribed", "อ่านรูปไม่ได้": "Cannot read the photo", "รูปต้องไม่เกิน 5 MB": "Photo must be 5 MB or smaller", "ข้อมูลใหญ่เกินไป (รูปต้องไม่เกิน 5 MB)": "Too large (photo must be 5 MB or smaller)", "รองรับเฉพาะไฟล์ PNG, JPG, WEBP": "Only PNG, JPG and WEBP are supported", "ไฟล์รูปเสียหาย": "The photo is damaged", "วันหมดอายุไม่ถูกต้อง": "Invalid expiry date",
  "สมัครสำเร็จ กรุณาเข้าสู่ระบบ": "Account created. Please log in", "ตั้งรหัสผ่านใหม่แล้ว กรุณาเข้าสู่ระบบ": "Password changed. Please log in", "บันทึกข้อมูลสุขภาพแล้ว": "Health information saved", "เพิ่มข้อมูลสุขภาพแล้ว": "Health information added", "นำออกจากกล่องยาแล้ว": "Removed from cabinet", "ลบออกจากรายการซื้อแล้ว": "Removed from shopping list", "ล้างรายการซื้อแล้ว": "Shopping list cleared", "เพิ่มในกล่องยาแล้ว (จำนวน #)": "Added to cabinet (quantity #)", "เพิ่มยาลำดับ # และสำรองไฟล์เดิมแล้ว": "Added medicine no. #; old file backed up",
  "กรุณาเข้าสู่ระบบ": "Please log in", "ไม่มีสิทธิ์ใช้คำสั่งนี้": "You do not have permission", "ไม่อนุญาต": "Not allowed", "อีเมล รหัสผ่าน หรือประเภทผู้ใช้ไม่ถูกต้อง": "Wrong email, password or user type", "รูปแบบอีเมลไม่ถูกต้อง เช่น name@example.com": "Invalid email, e.g. name@example.com", "เบอร์โทรต้องขึ้นต้นด้วย 0 และมี 9-10 หลัก": "Phone must start with 0 and have 9-10 digits", "รหัสผ่านต้องยาวอย่างน้อย 8 ตัว": "Password must be at least 8 characters", "รหัสผ่านต้องมีทั้งตัวอักษรและตัวเลข": "Password must include letters and numbers", "รหัสผ่านทั้งสองครั้งไม่ตรงกัน": "Passwords do not match", "อีเมลนี้ถูกใช้สมัครแล้ว": "This email is already registered", "ไม่พบอีเมลนี้ในระบบ": "Email not found", "กรุณาขอรหัส OTP ใหม่": "Please request a new OTP", "OTP ไม่ถูกต้องหรือหมดเวลา เหลือ # ครั้ง": "OTP is wrong or expired. # attempts left", "กรุณากรอกข้อมูลสุขภาพก่อน": "Please fill in your health information first", "กรอกข้อมูลสุขภาพแล้ว": "Health information is already filled in", "ถ้าไม่มี ให้ติ๊กช่อง ไม่มี": "If none, tick the \"No\" box", "ข้อมูลสุขภาพไม่ถูกต้อง": "Invalid health information", "ข้อมูลไม่ถูกต้อง": "Invalid data", "ประเภทไม่ถูกต้อง": "Invalid type", "รายการยาไม่ถูกต้อง": "Invalid medicine list", "ต้องเลือกยาอย่างน้อย 2 รายการ": "Choose at least 2 medicines", "พบยาที่แพ้หรือสารซ้ำ กรุณาติ๊กยืนยันก่อนบันทึก": "Allergy or duplicate found. Tick the confirmation before saving", "ไม่พบคนไข้": "Patient not found", "ไม่พบประวัตินี้": "Record not found", "ไม่พบยานี้ในกล่อง": "Not in the cabinet", "ไม่พบยานี้ในคลัง": "Not in the catalogue", "ไม่พบยานี้ในรายการซื้อ": "Not on the shopping list", "มียาชื่อนี้อยู่แล้ว (ลำดับ #)": "This medicine already exists (no. #)", "กรุณาระบุชื่อยา": "Please enter a medicine name", "ไม่พบหน้านี้": "Page not found", "ไม่พบรูป": "Photo not found", "สั่งยาซ้ำ": "Already prescribed", "จำนวนยา": "Quantity", "ลำดับยา": "Medicine number", "ประเภทผู้ใช้": "User type",
};
// ข้อความที่มีชื่อแทรกอยู่: [รูปแบบ, ฟังก์ชันสร้างข้อความอังกฤษ]
const PATTERNS_EN = [
  [/^สั่งซื้อยา (\S+) สำเร็จ$/, (a) => `Order ${a} placed`],
  [/^ยกเลิกคำสั่งซื้อ (\S+) แล้ว$/, (a) => `Order ${a} cancelled`],
  [/^ยกเลิกคำสั่งซื้อ (\S+) หรือไม่$/, (a) => `Cancel order ${a}?`],
  [/^ยินดีต้อนรับ (.+)$/, (a) => `Welcome, ${a}`],
  [/^เพิ่ม '(.+)' ในรายการซื้อแล้ว$/, (a) => `Added '${tr(a)}' to the shopping list`],
  [/^บันทึก '(.+)' แล้ว แต่ยานี้หมดอายุแล้ว ห้ามใช้$/, (a) => `Saved '${tr(a)}', but it has expired. Do not use it`],
  [/^บันทึก '(.+)' แล้ว$/, (a) => `Saved '${tr(a)}'`],
  [/^บันทึก (T\d+) เวลา (.+)$/, (a, b) => `Saved ${a} at ${b}`],
  [/^เพิ่มแล้ว แต่ยานี้ตรงกับประวัติแพ้ยา: (.+)$/, (a) => `Added, but this matches your drug allergy: ${a}`],
  [/^(.+) ตรงกับประวัติแพ้ยา: (.+)$/, (a, b) => `${tr(a)} matches the drug allergy: ${b}`],
  [/^นำ '(.+)' ออกจากกล่องยาหรือไม่$/, (a) => `Remove '${tr(a)}' from the cabinet?`],
  [/^กรุณากรอก(.+) หรือเลือกไม่มี$/, (a) => `Please fill in ${tr(a)} or tick none`],
  [/^กรุณากรอก(.+)$/, (a) => `Please fill in: ${tr(a)}`],
  [/^(.+) ต้องอยู่ระหว่าง (\d+) ถึง (\d+)$/, (a, b, c) => `${tr(a)} must be between ${b} and ${c}`],
  [/^(.+) ต้องเป็นตัวเลขจำนวนเต็ม$/, (a) => `${tr(a)} must be a whole number`],
  [/^(.+) ยาวเกินไป$/, (a) => `${tr(a)} is too long`],
  [/^(.+) ไม่ถูกต้อง$/, (a) => `${tr(a)} is invalid`],
  [/^สารซ้ำ (.+):$/, (a) => `Duplicate ${a}:`],
  [/^หมายเหตุ (.+)$/, (a) => `Note for ${tr(a)}`],
  [/^รูป (.+)$/, (a) => `Photo of ${tr(a)}`],
  [/^(\d+\. (?:\[ \] )?)(.+?)  จำนวน: (.+)$/, (a, b, c) => `${a}${tr(b)}  Qty: ${c}`],
  [/^เลขที่: (\S+)\s+วันเวลา: (.+)$/, (a, b) => `No.: ${a}    Date: ${b}`],
];
const DICT = { ...UI_EN, ...MEDICINE_EN };
let LANG = "th";
try { if (localStorage.getItem("lang") === "en") LANG = "en"; } catch { /* เบราว์เซอร์ปิดการจดจำ ใช้ภาษาไทย */ }

const hasThai = (s) => /[฀-๿]/.test(s);
const lookup = (s) => (Object.hasOwn(DICT, s) ? DICT[s] : null);

/** แปลข้อความ 1 ชิ้น ถ้าไม่พบคำแปลคืนข้อความเดิม */
function tr(s) {
  if (!hasThai(s)) return s;
  const exact = lookup(s);
  if (exact !== null) return exact;
  const numbers = [];                                   // แทนตัวเลขด้วย # แล้วค้นอีกครั้ง
  const template = lookup(s.replace(/\d+/g, (n) => { numbers.push(n); return "#"; }));
  if (template !== null && numbers.length) return template.replace(/#/g, () => numbers.shift());
  for (const [pattern, make] of PATTERNS_EN) {
    const m = s.match(pattern);
    if (m) return make(...m.slice(1));
  }
  let m = s.match(/^([^฀-๿a-zA-Z0-9(]+)([\s\S]+)$/);   // ไอคอนนำหน้า
  if (m) return m[1] + tr(m[2]);
  for (const sep of [" | ", " · ", ", "]) if (s.includes(sep)) return s.split(sep).map(tr).join(sep);
  m = s.match(/^(\d+\. )([\s\S]+)$/);                    // 12. ชื่อยา
  if (m) return m[1] + tr(m[2]);
  m = s.match(/^([^:]+):(\s*)([\s\S]*)$/);               // หัวข้อ: ค่า
  if (m && lookup(m[1]) !== null) return DICT[m[1]] + ":" + m[2] + tr(m[3]);
  m = s.match(/^([\s\S]+?)( \*)$/);                      // ช่องที่ต้องกรอก
  return m ? tr(m[1]) + m[2] : s;
}
/** แปลตามภาษาที่เลือก โดยคงช่องว่างหัวท้าย */
function T(s) {
  if (LANG === "th") return s;
  const m = String(s).match(/^(\s*)([\s\S]*?)(\s*)$/);
  return m[1] + tr(m[2]) + m[3];
}
const textT = (text) => text.split("\n").map(T).join("\n");

// ---------- แปลข้อความบนหน้าจอ (จำข้อความเดิมไว้ จึงสลับกลับได้โดยไม่ล้างฟอร์ม) ----------
const originals = new WeakMap();
const ATTRS = ["placeholder", "aria-label", "title", "alt"];
function translateValue(store, key, current, write) {
  const saved = store[key];
  const source = saved && saved.out === current ? saved.src : current;
  const out = T(source);
  store[key] = { src: source, out };
  if (out !== current) write(out);
}
function walk(root) {
  if (root.nodeType === Node.TEXT_NODE) return walkText(root);
  if (root.nodeType !== Node.ELEMENT_NODE) return;
  const texts = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  while (texts.nextNode()) walkText(texts.currentNode);
  for (const el of [root, ...root.querySelectorAll("[placeholder],[aria-label],[title],[alt],[data-dt]")]) {
    if (el.dataset.dt) el.textContent = new Date(el.dataset.dt).toLocaleString(LANG === "en" ? "en-GB" : "th-TH", { dateStyle: "medium", timeStyle: "short" });
    if (!originals.has(el)) originals.set(el, {});
    for (const a of ATTRS) if (el.hasAttribute(a)) translateValue(originals.get(el), a, el.getAttribute(a), (v) => el.setAttribute(a, v));
  }
}
function walkText(node) {
  const parent = node.parentElement;
  if (!parent || parent.closest("[translate=no],script,style,textarea")) return;
  if (!originals.has(node)) originals.set(node, {});
  translateValue(originals.get(node), "text", node.nodeValue, (v) => { node.nodeValue = v; });
}
function applyLanguage() {
  document.documentElement.lang = LANG;
  document.title = T("ระบบจัดการและตรวจสอบยาสามัญประจำบ้าน");
  walk(document.body);
  document.querySelectorAll(".lang button").forEach((b) => { const on = b.dataset.id === LANG; b.classList.toggle("on", on); b.setAttribute("aria-pressed", on); });
}
function setLanguage(lang) {
  LANG = lang;
  try { localStorage.setItem("lang", lang); } catch { /* ไม่จดจำก็ใช้งานได้ */ }
  applyLanguage();
}
new MutationObserver((changes) => { for (const c of changes) c.addedNodes.forEach(walk); }).observe(document.body, { childList: true, subtree: true });
document.documentElement.lang = LANG;
