"""Smart Dormitory Maintenance - ระบบแจ้งซ่อมและบริการหอพักนักศึกษา
IT234 Introduction to Database | กลุ่ม 3 สลึง
"""
import os
import sqlite3
from datetime import datetime

from flask import Flask, abort, flash, g, redirect, render_template, request, url_for

# ใช้ Absolute Path เสมอ -> หา database.db เจอทั้งตอนรันบนเครื่องและตอน Deploy บน PythonAnywhere
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_PATH = os.path.join(BASE_DIR, "database.db")

app = Flask(__name__)
app.secret_key = "it234-3salueng-smart-dormitory"

STATUSES = ["รอซ่อม", "กำลังซ่อม", "เสร็จแล้ว"]

# SQL JOIN หลักที่ใช้ซ้ำ: ใบแจ้งซ่อม + ตึก + ห้อง + ผู้แจ้ง + ช่าง
# (ช่างใช้ LEFT JOIN เพราะใบแจ้งซ่อมบางใบยังไม่ได้มอบหมายช่าง)
TICKET_SELECT = """
    SELECT t.ticket_id, t.issue_detail, t.status, t.created_date,
           b.building_name, r.room_number,
           te.full_name AS tenant_name, te.phone AS tenant_phone,
           tc.tech_name, tc.specialty
    FROM Repair_Tickets t
    JOIN Rooms r          ON t.room_id = r.room_id
    JOIN Buildings b      ON r.building_id = b.building_id
    JOIN Tenants te       ON t.tenant_id = te.tenant_id
    LEFT JOIN Technicians tc ON t.tech_id = tc.tech_id
"""


# ---------- การเชื่อมต่อฐานข้อมูล ----------
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def close_db(exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def form_options(db):
    """ข้อมูลสำหรับ Dropdown ในฟอร์มเพิ่ม/แก้ไข"""
    rooms = db.execute(
        """SELECT r.room_id, b.building_name, r.room_number
           FROM Rooms r JOIN Buildings b ON r.building_id = b.building_id
           ORDER BY b.building_name, r.room_number""").fetchall()
    tenants = db.execute(
        """SELECT te.tenant_id, te.full_name, te.room_id
           FROM Tenants te ORDER BY te.full_name""").fetchall()
    techs = db.execute("SELECT tech_id, tech_name, specialty FROM Technicians ORDER BY tech_name").fetchall()
    return rooms, tenants, techs


def get_ticket_or_404(db, ticket_id):
    row = db.execute(TICKET_SELECT + " WHERE t.ticket_id = ?", (ticket_id,)).fetchone()
    if row is None:
        abort(404)
    return row


# ---------- Dashboard ----------
@app.route("/")
def dashboard():
    db = get_db()
    counts = {s: 0 for s in STATUSES}
    for row in db.execute("SELECT status, COUNT(*) AS n FROM Repair_Tickets GROUP BY status"):
        counts[row["status"]] = row["n"]
    total = sum(counts.values())
    latest = db.execute(TICKET_SELECT + " ORDER BY t.created_date DESC, t.ticket_id DESC LIMIT 8").fetchall()
    return render_template("dashboard.html", total=total, counts=counts, latest=latest)


# ---------- CRUD: ใบแจ้งซ่อม ----------
@app.route("/tickets")
def tickets():
    db = get_db()
    status = request.args.get("status", "")
    sql, params = TICKET_SELECT, ()
    if status in STATUSES:
        sql += " WHERE t.status = ?"
        params = (status,)
    rows = db.execute(sql + " ORDER BY t.created_date DESC, t.ticket_id DESC", params).fetchall()
    return render_template("tickets.html", tickets=rows, statuses=STATUSES, current=status)


@app.route("/tickets/new", methods=["GET", "POST"])
def ticket_new():
    db = get_db()
    rooms, tenants, techs = form_options(db)
    if request.method == "POST":
        room_id = request.form.get("room_id", type=int)
        tenant_id = request.form.get("tenant_id", type=int)
        tech_id = request.form.get("tech_id", type=int)  # ว่างได้ -> None
        issue = request.form.get("issue_detail", "").strip()

        tenant = db.execute("SELECT room_id FROM Tenants WHERE tenant_id = ?", (tenant_id,)).fetchone()
        if not (room_id and tenant_id and issue):
            flash("กรุณาเลือกห้อง ผู้แจ้ง และกรอกอาการเสียให้ครบ", "error")
        elif tenant is None or tenant["room_id"] != room_id:
            flash("ผู้แจ้งที่เลือกไม่ได้พักอยู่ในห้องนี้ กรุณาเลือกใหม่", "error")
        else:
            db.execute(
                """INSERT INTO Repair_Tickets (room_id, tenant_id, tech_id, issue_detail, status, created_date)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (room_id, tenant_id, tech_id, issue, "รอซ่อม", datetime.now().strftime("%Y-%m-%d %H:%M")))
            db.commit()
            flash("เพิ่มใบแจ้งซ่อมแล้ว", "success")
            return redirect(url_for("tickets"))
    return render_template("ticket_form.html", ticket=None, rooms=rooms, tenants=tenants, techs=techs,
                           statuses=STATUSES, form=request.form)


@app.route("/tickets/<int:ticket_id>")
def ticket_detail(ticket_id):
    db = get_db()
    return render_template("ticket_detail.html", t=get_ticket_or_404(db, ticket_id))


@app.route("/tickets/<int:ticket_id>/edit", methods=["GET", "POST"])
def ticket_edit(ticket_id):
    db = get_db()
    ticket = get_ticket_or_404(db, ticket_id)
    _, _, techs = form_options(db)
    current = db.execute("SELECT tech_id FROM Repair_Tickets WHERE ticket_id = ?", (ticket_id,)).fetchone()
    if request.method == "POST":
        issue = request.form.get("issue_detail", "").strip()
        status = request.form.get("status", "")
        tech_id = request.form.get("tech_id", type=int)
        if not issue or status not in STATUSES:
            flash("กรุณากรอกอาการเสียและเลือกสถานะให้ถูกต้อง", "error")
        else:
            db.execute(
                "UPDATE Repair_Tickets SET issue_detail = ?, status = ?, tech_id = ? WHERE ticket_id = ?",
                (issue, status, tech_id, ticket_id))
            db.commit()
            flash("บันทึกการแก้ไขแล้ว", "success")
            return redirect(url_for("ticket_detail", ticket_id=ticket_id))
    return render_template("ticket_form.html", ticket=ticket, current_tech=current["tech_id"], techs=techs,
                           statuses=STATUSES, form=request.form)


@app.route("/tickets/<int:ticket_id>/delete", methods=["POST"])
def ticket_delete(ticket_id):
    db = get_db()
    get_ticket_or_404(db, ticket_id)
    db.execute("DELETE FROM Repair_Tickets WHERE ticket_id = ?", (ticket_id,))
    db.commit()
    flash(f"ลบใบแจ้งซ่อม #{ticket_id} แล้ว", "success")
    return redirect(url_for("tickets"))


# ---------- หน้าดูข้อมูลตารางอื่น (SQL JOIN) ----------
@app.route("/tenants")
def tenants():
    rows = get_db().execute(
        """SELECT te.tenant_id, te.full_name, te.phone, te.student_id,
                  b.building_name, r.room_number, r.room_type
           FROM Tenants te
           LEFT JOIN Rooms r     ON te.room_id = r.room_id
           LEFT JOIN Buildings b ON r.building_id = b.building_id
           ORDER BY b.building_name, r.room_number, te.full_name""").fetchall()
    return render_template("tenants.html", rows=rows)


@app.route("/rooms")
def rooms():
    rows = get_db().execute(
        """SELECT r.room_id, b.building_name, r.room_number, r.room_type, r.status,
                  COUNT(DISTINCT te.tenant_id) AS tenant_count,
                  COUNT(DISTINCT t.ticket_id)  AS ticket_count
           FROM Rooms r
           JOIN Buildings b          ON r.building_id = b.building_id
           LEFT JOIN Tenants te      ON te.room_id = r.room_id
           LEFT JOIN Repair_Tickets t ON t.room_id = r.room_id
           GROUP BY r.room_id
           ORDER BY b.building_name, r.room_number""").fetchall()
    return render_template("rooms.html", rows=rows)


@app.route("/buildings")
def buildings():
    rows = get_db().execute(
        """SELECT b.building_id, b.building_name, b.floors, COUNT(r.room_id) AS room_count
           FROM Buildings b LEFT JOIN Rooms r ON r.building_id = b.building_id
           GROUP BY b.building_id ORDER BY b.building_name""").fetchall()
    return render_template("buildings.html", rows=rows)


@app.route("/technicians")
def technicians():
    rows = get_db().execute(
        """SELECT tc.tech_id, tc.tech_name, tc.specialty, tc.phone,
                  COUNT(t.ticket_id) AS ticket_count,
                  SUM(CASE WHEN t.status != 'เสร็จแล้ว' THEN 1 ELSE 0 END) AS open_count
           FROM Technicians tc LEFT JOIN Repair_Tickets t ON t.tech_id = tc.tech_id
           GROUP BY tc.tech_id ORDER BY tc.tech_name""").fetchall()
    return render_template("technicians.html", rows=rows)


@app.errorhandler(404)
def not_found(e):
    return render_template("404.html"), 404


# สำคัญ: app.run() ต้องอยู่ในบล็อกนี้เท่านั้น เพื่อไม่ให้ขวาง WSGI บน PythonAnywhere
if __name__ == "__main__":
    app.run(debug=True)
