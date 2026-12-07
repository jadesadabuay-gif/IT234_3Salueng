# Smart Dormitory Maintenance – เอกสารประกอบรายงาน (กลุ่ม 3 สลึง, IT234)

## 1. Design Rationale (เหตุผลการออกแบบแต่ละตาราง)

| ตาราง | เหตุผลที่ต้องมี |
|---|---|
| **Buildings** | แยกข้อมูลอาคารออกมาเก็บครั้งเดียว ไม่ต้องเขียนชื่อตึกซ้ำในทุกห้อง (ลด Data Redundancy) ถ้าเปลี่ยนชื่อตึกแก้ที่เดียว |
| **Rooms** | เก็บห้องแต่ละห้องและสถานะ (ว่าง/มีผู้เช่า) แยกจากผู้เช่า เพราะห้องมีอยู่จริงแม้ไม่มีคนอยู่ และห้องเดียวอาจมีผู้เช่าหลายคน (ห้องคู่) |
| **Tenants** | เก็บข้อมูลผู้แจ้งซ่อม/ผู้พักอาศัย ผูกกับห้องที่พักอยู่ เพื่อรู้ว่าใครแจ้ง และติดต่อได้ที่เบอร์ไหน |
| **Technicians** | เก็บข้อมูลช่างและความเชี่ยวชาญ เพื่อมอบหมายงานให้ตรงสายงาน และรายงานภาระงานของช่างแต่ละคนได้ |
| **Repair_Tickets** | ตารางธุรกรรมหลักของระบบ บันทึกเหตุการณ์แจ้งซ่อมแต่ละครั้ง เชื่อมห้อง ผู้แจ้ง และช่างเข้าด้วยกัน พร้อมสถานะและวันที่ |

## 2. Relationship Logic (ตรรกะความเชื่อมโยง)

| ความสัมพันธ์ | ชนิด | เหตุผล |
|---|---|---|
| Buildings → Rooms | 1 : N | ตึกหนึ่งมีหลายห้อง แต่ห้องหนึ่งอยู่ในตึกเดียว (`Rooms.building_id` FK) |
| Rooms → Tenants | 1 : N | ห้องหนึ่งมีผู้เช่าได้หลายคน (ห้องคู่) ผู้เช่าหนึ่งคนอยู่ห้องเดียว (`Tenants.room_id` FK) |
| Rooms → Repair_Tickets | 1 : N | ห้องหนึ่งแจ้งซ่อมได้หลายครั้ง (`Repair_Tickets.room_id` FK) |
| Tenants → Repair_Tickets | 1 : N | ผู้เช่าหนึ่งคนแจ้งซ่อมได้หลายใบ (`Repair_Tickets.tenant_id` FK) |
| Technicians → Repair_Tickets | 1 : N | ช่างหนึ่งคนรับได้หลายงาน (`Repair_Tickets.tech_id` FK) ใบแจ้งซ่อมหนึ่งใบมีช่างได้ไม่เกิน 1 คน |

- `tech_id` เป็น **NULL ได้** เพราะใบแจ้งซ่อมที่เพิ่งสร้างยังไม่มีช่าง จึงใช้ **LEFT JOIN** กับ Technicians
- `Tenants.room_id` เป็น NULL ได้ เผื่อผู้เช่าย้ายออกหรือยังไม่ได้จัดห้อง
- ระบบตรวจสอบเพิ่มในโค้ดว่า ผู้แจ้งที่เลือกต้องพักอยู่ในห้องที่เลือกจริง
- เปิด `PRAGMA foreign_keys = ON` ทุกการเชื่อมต่อ เพื่อให้ SQLite บังคับ FK จริง (ค่าเริ่มต้นปิดอยู่)

## 3. Data Integrity

| ตาราง | คอลัมน์ | Data Type | ข้อกำหนด | เหตุผล |
|---|---|---|---|---|
| Buildings | building_id | INTEGER | PK, AUTOINCREMENT | ระบุตึกแบบไม่ซ้ำ |
| | building_name | TEXT | NOT NULL, UNIQUE | ต้องมีชื่อ และไม่ซ้ำกัน |
| | floors | INTEGER | – | จำนวนชั้นเป็นตัวเลข |
| Rooms | room_id | INTEGER | PK | |
| | building_id | INTEGER | FK, NOT NULL | ห้องต้องอยู่ในตึกที่มีจริง |
| | room_number | TEXT | NOT NULL | เก็บเป็น TEXT เพราะอาจมีเลข 0 นำหน้าหรือตัวอักษร |
| | room_type, status | TEXT | – | ข้อความอธิบาย |
| Tenants | tenant_id | INTEGER | PK | |
| | room_id | INTEGER | FK | อ้างอิงห้องที่มีจริง |
| | full_name | TEXT | NOT NULL | ต้องรู้ว่าใครคือผู้แจ้ง |
| | phone | TEXT | NOT NULL | ต้องติดต่อได้ (TEXT เพื่อเก็บเลข 0 นำหน้าและ “-”) |
| | student_id | TEXT | UNIQUE | รหัสนักศึกษา 1 รหัสต่อ 1 คน (TEXT รักษาเลข 0 นำหน้า) |
| Technicians | tech_id | INTEGER | PK | |
| | tech_name, specialty | TEXT | NOT NULL | ต้องรู้ชื่อและสายงานเพื่อมอบหมายงาน |
| | phone | TEXT | – | |
| Repair_Tickets | ticket_id | INTEGER | PK | เลขที่ใบแจ้งซ่อม |
| | room_id, tenant_id | INTEGER | FK, NOT NULL | ทุกใบต้องรู้ห้องและผู้แจ้ง |
| | tech_id | INTEGER | FK (NULL ได้) | ยังไม่มอบหมายช่างได้ |
| | issue_detail | TEXT | NOT NULL | ต้องระบุอาการเสีย |
| | status | TEXT | NOT NULL | รอซ่อม / กำลังซ่อม / เสร็จแล้ว (ตรวจค่าในโค้ด Flask) |
| | created_date | TEXT | NOT NULL | รูปแบบ `YYYY-MM-DD HH:MM` เรียงลำดับตามเวลาได้ตรงๆ (SQLite ไม่มีชนิด DATE จริง) |

## 4. SQL JOIN ที่ใช้ในระบบ

- **Dashboard / รายการใบแจ้งซ่อม:** `Repair_Tickets JOIN Rooms JOIN Buildings JOIN Tenants LEFT JOIN Technicians` → ชื่อตึก, เลขห้อง, ชื่อผู้แจ้ง, ชื่อช่าง
- **ผู้เช่า:** `Tenants LEFT JOIN Rooms LEFT JOIN Buildings` → ผู้เช่าพร้อมห้องและตึก
- **ห้องพัก / อาคาร / ช่าง:** JOIN + `GROUP BY` นับจำนวนผู้เช่า ใบแจ้งซ่อม และงานค้าง

---

## 5. ขั้นตอนนำโค้ดขึ้น GitHub (Repository: `IT234_3Salueng`)

1. สมัคร/ล็อกอิน GitHub แล้วกด **New repository** ตั้งชื่อ `IT234_3Salueng` (Public) **ไม่ต้องติ๊ก** Add README / .gitignore
2. แตกไฟล์ zip แล้วเปิด Terminal ในโฟลเดอร์ `IT234_3Salueng`
3. รันคำสั่ง (เปลี่ยน `YOUR_USERNAME` เป็นชื่อ GitHub ของคุณ):
   ```bash
   git init
   git add .
   git commit -m "Initial commit: Smart Dormitory Maintenance"
   git branch -M main
   git remote add origin https://github.com/YOUR_USERNAME/IT234_3Salueng.git
   git push -u origin main
   ```
4. ถ้า GitHub ขอรหัสผ่าน ให้ใช้ **Personal Access Token** (Settings → Developer settings → Tokens) แทนรหัสผ่าน
5. รีเฟรชหน้า Repo ตรวจว่ามี `app.py`, `seed.py`, `database.db`, `requirements.txt`, `.gitignore`, `templates/` และ **ไม่มี** `__pycache__/`

## 6. ขั้นตอน Deploy บน PythonAnywhere

1. สมัครบัญชี Beginner (ฟรี) ที่ pythonanywhere.com จำ **username** ไว้
2. เมนู **Consoles → Bash** แล้วรัน:
   ```bash
   git clone https://github.com/YOUR_USERNAME/IT234_3Salueng.git
   cd IT234_3Salueng
   mkvirtualenv --python=python3.10 venv
   pip install -r requirements.txt
   python seed.py
   ```
   - เลือกเวอร์ชัน Python ให้ตรงกับที่จะเลือกในหน้า Web (เช่น 3.10)
   - `python seed.py` จะสร้าง `database.db` ใหม่ด้วยข้อมูล 50 records (**ข้อมูลเดิมถูกล้าง** ใช้ครั้งแรก/ต้องการรีเซ็ตเท่านั้น)
3. แท็บ **Web → Add a new web app** → Next → เลือก **Manual configuration** (ไม่ใช่ Flask) → เลือก Python เวอร์ชันเดียวกับข้อ 2
4. ในหน้า Web ตั้งค่า:
   - **Source code:** `/home/USERNAME/IT234_3Salueng`
   - **Working directory:** `/home/USERNAME/IT234_3Salueng`
   - **Virtualenv:** `/home/USERNAME/.virtualenvs/venv`
5. กดลิงก์ **WSGI configuration file** (`/var/www/USERNAME_pythonanywhere_com_wsgi.py`) ลบโค้ดเดิมทั้งหมดแล้ววาง:
   ```python
   import sys

   project_home = '/home/USERNAME/IT234_3Salueng'
   if project_home not in sys.path:
       sys.path.insert(0, project_home)

   from app import app as application  # noqa
   ```
   กด **Save**
6. กลับหน้า Web กด **Reload** แล้วเปิด `https://USERNAME.pythonanywhere.com`
7. ถ้าแก้โค้ดภายหลัง: `cd ~/IT234_3Salueng && git pull` แล้วกด **Reload** (ไม่ต้องรัน seed.py ซ้ำ ไม่เช่นนั้นข้อมูลที่เพิ่ม/แก้จะหาย)
8. ถ้าเว็บขึ้น Error ดูที่ **Error log** ในหน้า Web (สาเหตุที่พบบ่อย: path ใน WSGI ผิด, Virtualenv ไม่ตรง, ยังไม่ติดตั้ง Flask)
