"""seed.py - สร้างตาราง 5 ตาราง และใส่ข้อมูลจำลองตารางละ 10 records (รวม 50)
รันด้วย:  python seed.py   (บน PythonAnywhere: python seed.py ใน Bash console)
"""
import os
import sqlite3

# Absolute path เดียวกับ app.py -> หา database.db เจอทั้งในเครื่องและบน PythonAnywhere
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_PATH = os.path.join(BASE_DIR, "database.db")

SCHEMA = """
PRAGMA foreign_keys = OFF;
DROP TABLE IF EXISTS Repair_Tickets;
DROP TABLE IF EXISTS Tenants;
DROP TABLE IF EXISTS Rooms;
DROP TABLE IF EXISTS Technicians;
DROP TABLE IF EXISTS Buildings;
PRAGMA foreign_keys = ON;

CREATE TABLE Buildings (
    building_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    building_name TEXT    NOT NULL UNIQUE,
    floors        INTEGER
);

CREATE TABLE Rooms (
    room_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    building_id  INTEGER NOT NULL,
    room_number  TEXT    NOT NULL,
    room_type    TEXT,
    status       TEXT,
    FOREIGN KEY (building_id) REFERENCES Buildings(building_id)
);

CREATE TABLE Tenants (
    tenant_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    room_id     INTEGER,
    full_name   TEXT    NOT NULL,
    phone       TEXT    NOT NULL,
    student_id  TEXT    UNIQUE,
    FOREIGN KEY (room_id) REFERENCES Rooms(room_id)
);

CREATE TABLE Technicians (
    tech_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    tech_name  TEXT NOT NULL,
    specialty  TEXT NOT NULL,
    phone      TEXT
);

CREATE TABLE Repair_Tickets (
    ticket_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    room_id       INTEGER NOT NULL,
    tenant_id     INTEGER NOT NULL,
    tech_id       INTEGER,
    issue_detail  TEXT    NOT NULL,
    status        TEXT    NOT NULL,
    created_date  TEXT    NOT NULL,
    FOREIGN KEY (room_id)   REFERENCES Rooms(room_id),
    FOREIGN KEY (tenant_id) REFERENCES Tenants(tenant_id),
    FOREIGN KEY (tech_id)   REFERENCES Technicians(tech_id)
);
"""

BUILDINGS = [  # (building_name, floors)
    ("อาคาร A", 5), ("อาคาร B", 5), ("อาคาร C", 6), ("อาคาร D", 6), ("อาคาร E", 4),
    ("อาคาร F", 4), ("อาคาร G", 7), ("อาคาร H", 7), ("อาคาร I", 3), ("อาคาร J", 8),
]

ROOMS = [  # (building_id, room_number, room_type, status)
    (1, "101", "ห้องเดี่ยว", "มีผู้เช่า"),
    (1, "102", "ห้องคู่", "มีผู้เช่า"),
    (2, "201", "ห้องเดี่ยว", "มีผู้เช่า"),
    (2, "305", "ห้องคู่", "มีผู้เช่า"),
    (3, "412", "ห้องเดี่ยว", "มีผู้เช่า"),
    (4, "203", "ห้องเดี่ยว", "มีผู้เช่า"),
    (5, "108", "ห้องคู่", "มีผู้เช่า"),
    (6, "310", "ห้องเดี่ยว", "มีผู้เช่า"),
    (7, "501", "ห้องสตูดิโอ", "ว่าง"),
    (8, "604", "ห้องคู่", "ว่าง"),
]

TENANTS = [  # (room_id, full_name, phone, student_id)
    (1, "สมชาย ใจดี", "081-234-5601", "6610001001"),
    (2, "ณัฐธิดา สุขสวัสดิ์", "082-345-6702", "6610001002"),
    (2, "พิมพ์ชนก รักเรียน", "083-456-7803", "6610001003"),
    (3, "กิตติพงษ์ มั่นคง", "084-567-8904", "6610001004"),
    (4, "ธนากร วงศ์ไทย", "085-678-9005", "6610001005"),
    (4, "อรอุมา แก้วมณี", "086-789-0106", "6610001006"),
    (5, "วรพล เจริญสุข", "087-890-1207", "6610001007"),
    (6, "ปวีณา ศรีสมบูรณ์", "088-901-2308", "6610001008"),
    (7, "ชยพล บุญมา", "089-012-3409", "6610001009"),
    (8, "สุภัสสร พันธุ์ดี", "090-123-4510", "6610001010"),
]

TECHNICIANS = [  # (tech_name, specialty, phone)
    ("ช่างสมศักดิ์ ไฟฟ้า", "ช่างไฟฟ้า", "091-111-0001"),
    ("ช่างประหยัด ประปา", "ช่างประปา", "091-111-0002"),
    ("ช่างเย็นใจ แอร์", "ช่างแอร์", "091-111-0003"),
    ("ช่างไม้ แข็งแรง", "ช่างเฟอร์นิเจอร์", "091-111-0004"),
    ("ช่างเน็ต เร็วแรง", "ช่างเครือข่าย/อินเทอร์เน็ต", "091-111-0005"),
    ("ช่างสี สดใส", "ช่างทาสี", "091-111-0006"),
    ("ช่างทวี ทั่วไป", "ช่างทั่วไป", "091-111-0007"),
    ("ช่างกุญแจ ไขได้", "ช่างกุญแจ", "091-111-0008"),
    ("ช่างบานเลื่อน ปิดสนิท", "ช่างประตู-หน้าต่าง", "091-111-0009"),
    ("ช่างสุขา ภัณฑ์ดี", "ช่างสุขภัณฑ์", "091-111-0010"),
]

TICKETS = [  # (room_id, tenant_id, tech_id|None, issue_detail, status, created_date)
    (1, 1, 1, "หลอดไฟในห้องน้ำขาด เปิดไม่ติด", "เสร็จแล้ว", "2026-11-02 08:15"),
    (2, 2, 3, "แอร์ไม่เย็น และมีน้ำหยดจากตัวเครื่อง", "กำลังซ่อม", "2026-11-10 19:40"),
    (2, 3, 2, "ก๊อกน้ำอ่างล้างหน้ารั่วตลอดเวลา", "รอซ่อม", "2026-11-18 07:55"),
    (3, 4, 5, "อินเทอร์เน็ตในห้องใช้งานไม่ได้", "เสร็จแล้ว", "2026-11-05 21:10"),
    (4, 5, None, "บานพับตู้เสื้อผ้าหลุด ประตูตู้ห้อย", "รอซ่อม", "2026-12-01 10:30"),
    (4, 6, 3, "แอร์มีเสียงดังผิดปกติ ตอนกลางคืน", "กำลังซ่อม", "2026-12-02 22:05"),
    (5, 7, 6, "สีผนังลอกเป็นแผ่นใกล้หน้าต่าง", "เสร็จแล้ว", "2026-11-20 13:20"),
    (6, 8, 9, "หน้าต่างปิดไม่สนิท มีลมและฝนสาด", "รอซ่อม", "2026-12-04 16:45"),
    (7, 9, 8, "กุญแจประตูห้องฝืด เปิดยาก", "เสร็จแล้ว", "2026-11-25 09:00"),
    (8, 10, 10, "ชักโครกน้ำไหลไม่หยุด", "กำลังซ่อม", "2026-12-06 18:30"),
]


def main():
    conn = sqlite3.connect(DB_PATH)
    conn.executescript(SCHEMA)
    conn.executemany("INSERT INTO Buildings (building_name, floors) VALUES (?, ?)", BUILDINGS)
    conn.executemany("INSERT INTO Rooms (building_id, room_number, room_type, status) VALUES (?, ?, ?, ?)", ROOMS)
    conn.executemany("INSERT INTO Tenants (room_id, full_name, phone, student_id) VALUES (?, ?, ?, ?)", TENANTS)
    conn.executemany("INSERT INTO Technicians (tech_name, specialty, phone) VALUES (?, ?, ?)", TECHNICIANS)
    conn.executemany(
        "INSERT INTO Repair_Tickets (room_id, tenant_id, tech_id, issue_detail, status, created_date) "
        "VALUES (?, ?, ?, ?, ?, ?)", TICKETS)
    conn.commit()

    total = 0
    for t in ("Buildings", "Rooms", "Tenants", "Technicians", "Repair_Tickets"):
        n = conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
        total += n
        print(f"{t:<16} {n} records")
    print(f"รวมทั้งหมด {total} records -> {DB_PATH}")
    conn.close()


if __name__ == "__main__":
    main()
