from flask import Flask, request, jsonify, render_template_string
import sqlite3
from datetime import datetime
import os

app = Flask(__name__)

DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "smartbus.db")


# ============================================================
# DATABASE
# ============================================================

def db():
    connection = sqlite3.connect(DB_FILE, timeout=10)
    connection.row_factory = sqlite3.Row
    return connection


def init_database():
    connection = db()
    cursor = connection.cursor()

    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS buses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            bus_no TEXT UNIQUE NOT NULL,
            route TEXT DEFAULT '',
            driver TEXT DEFAULT '',
            driver_phone TEXT DEFAULT '',
            capacity INTEGER DEFAULT 50,
            passengers INTEGER DEFAULT 0,
            status TEXT DEFAULT 'Active',
            speed INTEGER DEFAULT 0,
            latitude REAL DEFAULT 17.0000,
            longitude REAL DEFAULT 81.7800,
            next_stop TEXT DEFAULT '',
            eta TEXT DEFAULT '--',
            last_update TEXT DEFAULT ''
        );

        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            department TEXT DEFAULT '',
            year TEXT DEFAULT '',
            bus_no TEXT DEFAULT '',
            pickup_stop TEXT DEFAULT '',
            parent_phone TEXT DEFAULT '',
            status TEXT DEFAULT 'Active'
        );

        CREATE TABLE IF NOT EXISTS drivers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT DEFAULT '',
            license TEXT DEFAULT '',
            bus_no TEXT DEFAULT '',
            status TEXT DEFAULT 'Available'
        );

        CREATE TABLE IF NOT EXISTS routes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            start_point TEXT DEFAULT '',
            destination TEXT DEFAULT '',
            stops INTEGER DEFAULT 0,
            distance TEXT DEFAULT '',
            status TEXT DEFAULT 'Active'
        );

        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            message TEXT NOT NULL,
            severity TEXT DEFAULT 'Info',
            bus_no TEXT DEFAULT '',
            created_at TEXT DEFAULT ''
        );

        CREATE TABLE IF NOT EXISTS trips (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            bus_no TEXT DEFAULT '',
            route TEXT DEFAULT '',
            driver TEXT DEFAULT '',
            passengers INTEGER DEFAULT 0,
            start_time TEXT DEFAULT '',
            end_time TEXT DEFAULT '',
            status TEXT DEFAULT 'Completed'
        );
    """)

    # --------------------------------------------------------
    # DEMO DATA
    # --------------------------------------------------------

    if cursor.execute("SELECT COUNT(*) FROM buses").fetchone()[0] == 0:

        buses = [
            (
                "BUS-101",
                "Route A",
                "Rahul Kumar",
                "9876543210",
                50,
                38,
                "Active",
                42,
                17.0000,
                81.7800,
                "Main Gate",
                "5 min"
            ),
            (
                "BUS-102",
                "Route B",
                "Arjun Reddy",
                "9876543211",
                50,
                27,
                "Active",
                35,
                17.0050,
                81.7850,
                "Railway Station",
                "8 min"
            ),
            (
                "BUS-103",
                "Route C",
                "Suresh Rao",
                "9876543212",
                50,
                44,
                "Delayed",
                18,
                17.0100,
                81.7900,
                "Market",
                "15 min"
            ),
            (
                "BUS-104",
                "Route D",
                "Vikram Singh",
                "9876543213",
                50,
                31,
                "Active",
                48,
                17.0150,
                81.7950,
                "Airport Road",
                "6 min"
            ),
            (
                "BUS-105",
                "Route E",
                "Imran Khan",
                "9876543214",
                50,
                0,
                "Offline",
                0,
                17.0200,
                81.8000,
                "North Gate",
                "--"
            )
        ]

        cursor.executemany("""
            INSERT INTO buses
            (
                bus_no, route, driver, driver_phone,
                capacity, passengers, status, speed,
                latitude, longitude, next_stop, eta
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, buses)

    if cursor.execute("SELECT COUNT(*) FROM students").fetchone()[0] == 0:

        students = [
            ("STU-1001", "Tayeeba", "ECE", "3rd Year",
             "BUS-101", "Main Gate", "9876500001", "Active"),

            ("STU-1002", "Shainaz", "ECE", "3rd Year",
             "BUS-101", "Central Stop", "9876500002", "Active"),

            ("STU-1003", "Khalid", "CAI", "2nd Year",
             "BUS-102", "Railway Station", "9876500003", "Active"),

            ("STU-1004", "Ayesha", "CSE", "1st Year",
             "BUS-103", "Market", "9876500004", "Active"),

            ("STU-1005", "Sana", "EEE", "4th Year",
             "BUS-104", "Airport Road", "9876500005", "Active"),

            ("STU-1006", "Zoya", "CSE", "2nd Year",
             "BUS-101", "College Gate", "9876500006", "Active")
        ]

        cursor.executemany("""
            INSERT INTO students
            (
                student_id, name, department, year,
                bus_no, pickup_stop, parent_phone, status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, students)

    if cursor.execute("SELECT COUNT(*) FROM drivers").fetchone()[0] == 0:

        drivers = [
            ("Rahul Kumar", "9876543210", "DL-001", "BUS-101", "Driving"),
            ("Arjun Reddy", "9876543211", "DL-002", "BUS-102", "Driving"),
            ("Suresh Rao", "9876543212", "DL-003", "BUS-103", "Driving"),
            ("Vikram Singh", "9876543213", "DL-004", "BUS-104", "Driving"),
            ("Imran Khan", "9876543214", "DL-005", "BUS-105", "Off Duty")
        ]

        cursor.executemany("""
            INSERT INTO drivers
            (name, phone, license, bus_no, status)
            VALUES (?, ?, ?, ?, ?)
        """, drivers)

    if cursor.execute("SELECT COUNT(*) FROM routes").fetchone()[0] == 0:

        routes = [
            ("Route A", "College", "City Center", 8, "12.5 km", "Active"),
            ("Route B", "College", "Railway Station", 6, "9.2 km", "Active"),
            ("Route C", "College", "Downtown", 10, "15.8 km", "Active"),
            ("Route D", "College", "Airport", 7, "18.4 km", "Active"),
            ("Route E", "College", "North Gate", 5, "8.7 km", "Active")
        ]

        cursor.executemany("""
            INSERT INTO routes
            (name, start_point, destination, stops, distance, status)
            VALUES (?, ?, ?, ?, ?, ?)
        """, routes)

    if cursor.execute("SELECT COUNT(*) FROM alerts").fetchone()[0] == 0:

        now = datetime.now().strftime("%d-%m-%Y %H:%M")

        alerts = [
            (
                "Bus Delayed",
                "BUS-103 is currently running slower than expected.",
                "Warning",
                "BUS-103",
                now
            ),
            (
                "Maintenance Required",
                "BUS-105 requires a maintenance inspection.",
                "Critical",
                "BUS-105",
                now
            ),
            (
                "Route Information",
                "Route A is operating normally.",
                "Info",
                "BUS-101",
                now
            )
        ]

        cursor.executemany("""
            INSERT INTO alerts
            (title, message, severity, bus_no, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, alerts)

    connection.commit()
    connection.close()


# ============================================================
# DATA HELPERS
# ============================================================

def get_all_data():

    connection = db()

    buses = connection.execute(
        "SELECT * FROM buses ORDER BY id"
    ).fetchall()

    students = connection.execute(
        "SELECT * FROM students ORDER BY id DESC"
    ).fetchall()

    drivers = connection.execute(
        "SELECT * FROM drivers ORDER BY id DESC"
    ).fetchall()

    routes = connection.execute(
        "SELECT * FROM routes ORDER BY id"
    ).fetchall()

    alerts = connection.execute(
        "SELECT * FROM alerts ORDER BY id DESC"
    ).fetchall()

    trips = connection.execute(
        "SELECT * FROM trips ORDER BY id DESC"
    ).fetchall()

    stats = {
        "buses": connection.execute(
            "SELECT COUNT(*) FROM buses"
        ).fetchone()[0],

        "active": connection.execute(
            "SELECT COUNT(*) FROM buses WHERE status='Active'"
        ).fetchone()[0],

        "delayed": connection.execute(
            "SELECT COUNT(*) FROM buses WHERE status='Delayed'"
        ).fetchone()[0],

        "offline": connection.execute(
            "SELECT COUNT(*) FROM buses WHERE status='Offline'"
        ).fetchone()[0],

        "students": connection.execute(
            "SELECT COUNT(*) FROM students"
        ).fetchone()[0],

        "drivers": connection.execute(
            "SELECT COUNT(*) FROM drivers"
        ).fetchone()[0],

        "passengers": connection.execute(
            "SELECT COALESCE(SUM(passengers),0) FROM buses"
        ).fetchone()[0],

        "alerts": connection.execute(
            "SELECT COUNT(*) FROM alerts"
        ).fetchone()[0]
    }

    connection.close()

    return buses, students, drivers, routes, alerts, trips, stats


# ============================================================
# HTML
# ============================================================

HTML = r"""
<!DOCTYPE html>

<html>

<head>

<meta charset="UTF-8">

<meta name="viewport"
      content="width=device-width, initial-scale=1.0">

<title>SmartBus College Transport</title>

<link rel="preconnect"
      href="https://fonts.googleapis.com">

<link rel="preconnect"
      href="https://fonts.gstatic.com" crossorigin>

<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap"
      rel="stylesheet">

<style>

* {
    box-sizing: border-box;
}

body {
    margin: 0;
    font-family: Inter, Arial, sans-serif;
    background: #f4f7fb;
    color: #172033;
}

button,
input,
select {
    font-family: inherit;
}

.app {
    min-height: 100vh;
}

/* =========================================================
SIDEBAR
========================================================= */

.sidebar {
    position: fixed;
    left: 0;
    top: 0;
    bottom: 0;

    width: 255px;

    background:
        linear-gradient(
            180deg,
            #101827 0%,
            #18243d 100%
        );

    color: white;

    padding: 20px 14px;

    z-index: 1000;

    overflow-y: auto;
}

.logo {
    display: flex;
    align-items: center;
    gap: 12px;

    padding: 8px 10px 25px;
}

.logo-icon {
    width: 46px;
    height: 46px;

    border-radius: 14px;

    display: flex;
    align-items: center;
    justify-content: center;

    background:
        linear-gradient(
            135deg,
            #635bff,
            #00c6ff
        );

    font-size: 23px;

    box-shadow:
        0 10px 30px
        rgba(0,198,255,.2);
}

.logo h2 {
    margin: 0;
    font-size: 18px;
}

.logo small {
    color: #8798b7;
    font-size: 10px;
}

.menu-title {
    color: #687b9f;
    font-size: 10px;
    font-weight: 800;

    padding: 15px 12px 7px;

    text-transform: uppercase;
}

.nav {
    display: flex;
    flex-direction: column;
    gap: 4px;
}

.nav button {
    border: 0;
    width: 100%;

    background: transparent;

    color: #aebbd0;

    text-align: left;

    padding: 12px;

    border-radius: 10px;

    cursor: pointer;

    font-size: 13px;
    font-weight: 600;

    transition: .2s;
}

.nav button:hover {
    background: rgba(255,255,255,.07);
    color: white;
}

.nav button.active {
    background:
        linear-gradient(
            90deg,
            #635bff,
            #756cff
        );

    color: white;

    box-shadow:
        0 8px 20px
        rgba(99,91,255,.25);
}

.nav-icon {
    display: inline-block;
    width: 28px;
}

/* =========================================================
MAIN
========================================================= */

.main {
    margin-left: 255px;
    min-height: 100vh;
}

.topbar {
    height: 75px;

    background: white;

    border-bottom:
        1px solid #e7ebf2;

    display: flex;
    align-items: center;
    justify-content: space-between;

    padding: 0 28px;

    position: sticky;
    top: 0;

    z-index: 100;
}

.top-title h1 {
    margin: 0;
    font-size: 20px;
}

.top-title p {
    margin: 4px 0 0;
    color: #8995a8;
    font-size: 11px;
}

.top-actions {
    display: flex;
    align-items: center;
    gap: 10px;
}

.icon-btn {
    width: 39px;
    height: 39px;

    border: 1px solid #e2e6ed;
    border-radius: 10px;

    background: white;

    cursor: pointer;

    font-size: 16px;
}

.admin {
    display: flex;
    align-items: center;
    gap: 9px;

    border-left: 1px solid #e7ebf1;

    padding-left: 12px;
}

.avatar {
    width: 38px;
    height: 38px;

    border-radius: 50%;

    display: flex;
    align-items: center;
    justify-content: center;

    background:
        linear-gradient(
            135deg,
            #635bff,
            #00c6ff
        );

    color: white;
    font-weight: 800;
}

.admin strong {
    display: block;
    font-size: 12px;
}

.admin small {
    color: #909bad;
    font-size: 10px;
}

/* =========================================================
CONTENT
========================================================= */

.content {
    padding: 27px;
}

.page {
    display: none;
}

.page.active {
    display: block;
}

.heading {
    display: flex;
    justify-content: space-between;
    align-items: center;

    margin-bottom: 20px;
}

.heading h2 {
    margin: 0;
    font-size: 21px;
}

.heading p {
    color: #8995a8;
    margin: 5px 0 0;
    font-size: 12px;
}

/* =========================================================
BUTTONS
========================================================= */

.primary {
    border: 0;

    background:
        linear-gradient(
            135deg,
            #635bff,
            #796eff
        );

    color: white;

    padding: 10px 15px;

    border-radius: 10px;

    font-size: 12px;
    font-weight: 700;

    cursor: pointer;

    box-shadow:
        0 7px 20px
        rgba(99,91,255,.2);
}

.secondary {
    border: 1px solid #dfe4ec;

    background: white;

    color: #536076;

    padding: 9px 13px;

    border-radius: 9px;

    cursor: pointer;

    font-size: 11px;
}

/* =========================================================
STAT CARDS
========================================================= */

.stats {
    display: grid;

    grid-template-columns:
        repeat(5, 1fr);

    gap: 15px;

    margin-bottom: 20px;
}

.stat {
    background: white;

    border:
        1px solid #e7ebf2;

    border-radius: 17px;

    padding: 17px;

    position: relative;

    overflow: hidden;
}

.stat-icon {
    width: 41px;
    height: 41px;

    display: flex;
    align-items: center;
    justify-content: center;

    border-radius: 11px;

    font-size: 19px;
}

.blue .stat-icon {
    background: #eaf2ff;
}

.green .stat-icon {
    background: #e7f9ee;
}

.orange .stat-icon {
    background: #fff5df;
}

.red .stat-icon {
    background: #ffeded;
}

.purple .stat-icon {
    background: #f1eaff;
}

.stat h3 {
    margin: 15px 0 3px;

    font-size: 27px;
}

.stat p {
    margin: 0;

    color: #8b96a8;

    font-size: 11px;
}

.stat small {
    display: block;

    margin-top: 8px;

    color: #16a34a;

    font-size: 9px;
}

/* =========================================================
CARDS
========================================================= */

.grid {
    display: grid;
    gap: 18px;
}

.grid-2 {
    grid-template-columns: 1.5fr 1fr;
}

.grid-3 {
    grid-template-columns: repeat(3,1fr);
}

.card {
    background: white;

    border:
        1px solid #e7ebf2;

    border-radius: 17px;

    overflow: hidden;
}

.card-header {
    min-height: 58px;

    padding: 14px 18px;

    display: flex;
    align-items: center;
    justify-content: space-between;

    border-bottom:
        1px solid #edf0f4;
}

.card-header h3 {
    margin: 0;
    font-size: 14px;
}

.card-header span {
    color: #8c97a9;
    font-size: 10px;
}

.card-body {
    padding: 18px;
}

/* =========================================================
MAP
========================================================= */

.map {
    height: 390px;

    position: relative;

    overflow: hidden;

    background-color: #f4f7fb;

    background-image:
        linear-gradient(
            35deg,
            rgba(99,91,255,.035) 12%,
            transparent 12.5%,
            transparent 87%,
            rgba(99,91,255,.035) 87.5%
        );

    background-size: 55px 55px;
}

.road {
    position: absolute;

    height: 9px;

    background: #dce2eb;

    border-radius: 20px;
}

.r1 {
    width: 700px;
    top: 120px;
    left: -40px;
    transform: rotate(15deg);
}

.r2 {
    width: 700px;
    top: 290px;
    left: 30px;
    transform: rotate(-10deg);
}

.r3 {
    width: 500px;
    top: 40px;
    left: 310px;
    transform: rotate(90deg);
}

.bus-marker {
    position: absolute;

    width: 46px;
    height: 46px;

    background: white;

    border-radius: 14px;

    display: flex;
    align-items: center;
    justify-content: center;

    font-size: 21px;

    box-shadow:
        0 8px 25px
        rgba(31,41,55,.17);

    cursor: pointer;

    transition: .25s;
}

.bus-marker:hover {
    transform: scale(1.15);
}

.bus-marker::after {
    content: "";

    position: absolute;

    right: -2px;
    top: -2px;

    width: 9px;
    height: 9px;

    border-radius: 50%;

    border: 2px solid white;

    background: #22c55e;
}

.bus-marker.delayed::after {
    background: #f59e0b;
}

.bus-marker.offline::after {
    background: #ef4444;
}

.m1 { left: 14%; top: 25%; }
.m2 { left: 43%; top: 50%; }
.m3 { left: 68%; top: 23%; }
.m4 { left: 80%; top: 64%; }
.m5 { left: 27%; top: 72%; }

/* =========================================================
BADGES
========================================================= */

.badge {
    display: inline-flex;

    align-items: center;
    gap: 5px;

    padding: 5px 9px;

    border-radius: 30px;

    font-size: 9px;
    font-weight: 800;
}

.badge::before {
    content: "";

    width: 5px;
    height: 5px;

    border-radius: 50%;
}

.success {
    background: #e8f9ef;
    color: #15803d;
}

.success::before {
    background: #22c55e;
}

.warning {
    background: #fff6df;
    color: #b45309;
}

.warning::before {
    background: #f59e0b;
}

.danger {
    background: #ffeded;
    color: #dc2626;
}

.danger::before {
    background: #ef4444;
}

.info {
    background: #edf4ff;
    color: #2563eb;
}

.info::before {
    background: #3b82f6;
}

/* =========================================================
BUS LIST
========================================================= */

.bus-list {
    display: flex;
    flex-direction: column;
    gap: 9px;
}

.bus-item {
    padding: 11px;

    border:
        1px solid #edf0f5;

    border-radius: 12px;

    display: flex;
    align-items: center;
    justify-content: space-between;
}

.bus-left {
    display: flex;
    align-items: center;
    gap: 10px;
}

.bus-icon {
    width: 38px;
    height: 38px;

    background:
        linear-gradient(
            135deg,
            #635bff,
            #00c6ff
        );

    color: white;

    border-radius: 10px;

    display: flex;
    align-items: center;
    justify-content: center;
}

.bus-left strong {
    font-size: 11px;
}

.bus-left small {
    display: block;

    color: #8d98aa;

    margin-top: 3px;

    font-size: 9px;
}

/* =========================================================
TABLE
========================================================= */

.table-wrap {
    overflow-x: auto;
}

table {
    width: 100%;
    border-collapse: collapse;
}

th {
    text-align: left;

    padding: 12px 14px;

    color: #8b96a8;

    background: #fafbfd;

    font-size: 9px;

    white-space: nowrap;
}

td {
    padding: 13px 14px;

    border-top:
        1px solid #edf0f4;

    font-size: 11px;

    white-space: nowrap;
}

tr:hover td {
    background: #fafbff;
}

.action {
    padding: 6px 8px;

    border: 0;

    border-radius: 7px;

    cursor: pointer;

    font-size: 9px;

    margin-right: 3px;
}

.edit {
    background: #edf3ff;
    color: #4169e1;
}

.delete {
    background: #fff0f0;
    color: #dc2626;
}

/* =========================================================
SEARCH
========================================================= */

.search {
    padding: 9px 11px;

    border:
        1px solid #dfe4ec;

    border-radius: 9px;

    outline: none;

    font-size: 11px;
}

.search:focus {
    border-color: #635bff;
}

/* =========================================================
ALERTS
========================================================= */

.alert {
    padding: 14px;

    border-radius: 12px;

    margin-bottom: 10px;

    display: flex;

    align-items: center;

    gap: 12px;
}

.alert-critical {
    background: #fff0f0;
    border: 1px solid #ffd7d7;
}

.alert-warning {
    background: #fff8e8;
    border: 1px solid #ffe6af;
}

.alert-info {
    background: #eef6ff;
    border: 1px solid #d6e8ff;
}

.alert-icon {
    font-size: 21px;
}

.alert strong {
    font-size: 11px;
}

.alert p {
    margin: 4px 0 0;

    color: #758196;

    font-size: 10px;
}

/* =========================================================
DRIVER / STUDENT CARDS
========================================================= */

.person-card {
    padding: 18px;
}

.person-top {
    display: flex;
    align-items: center;
    gap: 11px;
}

.person-avatar {
    width: 43px;
    height: 43px;

    border-radius: 12px;

    background:
        linear-gradient(
            135deg,
            #635bff,
            #00c6ff
        );

    color: white;

    display: flex;
    align-items: center;
    justify-content: center;

    font-weight: 800;
}

.person-top strong {
    font-size: 12px;
}

.person-top small {
    display: block;

    color: #8c97a8;

    margin-top: 3px;

    font-size: 9px;
}

.person-info {
    margin-top: 15px;

    border-top:
        1px solid #edf0f4;

    padding-top: 13px;

    color: #728096;

    font-size: 10px;

    line-height: 1.9;
}

/* =========================================================
FORMS
========================================================= */

.form-grid {
    display: grid;

    grid-template-columns:
        repeat(2,1fr);

    gap: 13px;
}

.form-group label {
    display: block;

    margin-bottom: 5px;

    color: #69758a;

    font-size: 10px;
    font-weight: 700;
}

.form-group input,
.form-group select {
    width: 100%;

    padding: 10px;

    border:
        1px solid #dfe4ec;

    border-radius: 8px;

    outline: none;

    font-size: 11px;
}

/* =========================================================
ANALYTICS
========================================================= */

.chart {
    height: 250px;

    display: flex;

    align-items: flex-end;

    gap: 15px;

    padding: 15px;
}

.bar {
    flex: 1;

    min-width: 20px;

    background:
        linear-gradient(
            180deg,
            #635bff,
            #a09aff
        );

    border-radius: 7px 7px 2px 2px;

    position: relative;
}

.bar span {
    position: absolute;

    bottom: -20px;

    left: 50%;

    transform: translateX(-50%);

    color: #8b96a8;

    font-size: 9px;
}

/* =========================================================
WHATSAPP
========================================================= */

.whatsapp-card {
    display: flex;
    align-items: center;
    gap: 18px;

    padding: 22px;
}

.whatsapp-icon {
    width: 65px;
    height: 65px;

    border-radius: 18px;

    background: #25d366;

    color: white;

    display: flex;
    align-items: center;
    justify-content: center;

    font-size: 34px;
}

.integration-status {
    margin-left: auto;

    text-align: right;
}

.integration-status strong {
    color: #16a34a;
    font-size: 12px;
}

.integration-status small {
    display: block;

    color: #8b96a8;

    margin-top: 4px;

    font-size: 9px;
}

/* =========================================================
MOBILE
========================================================= */

.mobile-btn {
    display: none;
}

@media(max-width:1100px) {

    .stats {
        grid-template-columns:
            repeat(3,1fr);
    }

    .grid-2 {
        grid-template-columns: 1fr;
    }

}

@media(max-width:750px) {

    .sidebar {
        transform: translateX(-100%);
        transition: .25s;
    }

    .sidebar.open {
        transform: translateX(0);
    }

    .main {
        margin-left: 0;
    }

    .mobile-btn {
        display: block;

        border: 0;

        background: white;

        font-size: 21px;

        margin-right: 10px;

        cursor: pointer;
    }

    .admin-info {
        display: none;
    }

    .stats {
        grid-template-columns:
            repeat(2,1fr);
    }

    .grid-3 {
        grid-template-columns: 1fr;
    }

    .content {
        padding: 15px;
    }

}

@media(max-width:470px) {

    .stats {
        grid-template-columns: 1fr;
    }

    .form-grid {
        grid-template-columns: 1fr;
    }

    .heading {
        align-items: flex-start;
        gap: 10px;
        flex-direction: column;
    }

}

</style>

</head>


<body>


<div class="app">


<!-- =====================================================
SIDEBAR
===================================================== -->

<aside class="sidebar" id="sidebar">

    <div class="logo">

        <div class="logo-icon">
            🚌
        </div>

        <div>
            <h2>SmartBus</h2>
            <small>College Transport</small>
        </div>

    </div>


    <div class="menu-title">
        Main Menu
    </div>


    <div class="nav">

        <button class="active"
                onclick="showPage('dashboard',this)">
            <span class="nav-icon">📊</span>
            Dashboard
        </button>

        <button onclick="showPage('tracking',this)">
            <span class="nav-icon">📍</span>
            Live Tracking
        </button>

        <button onclick="showPage('students',this)">
            <span class="nav-icon">🎓</span>
            Students
        </button>

        <button onclick="showPage('buses',this)">
            <span class="nav-icon">🚌</span>
            Buses
        </button>

        <button onclick="showPage('drivers',this)">
            <span class="nav-icon">👨‍✈️</span>
            Drivers
        </button>

        <button onclick="showPage('routes',this)">
            <span class="nav-icon">🛣️</span>
            Routes
        </button>

        <button onclick="showPage('alerts',this)">
            <span class="nav-icon">🔔</span>
            Alerts
        </button>

        <button onclick="showPage('trips',this)">
            <span class="nav-icon">🕘</span>
            Trip History
        </button>

        <button onclick="showPage('analytics',this)">
            <span class="nav-icon">📈</span>
            Analytics
        </button>

    </div>


    <div class="menu-title">
        Integrations
    </div>


    <div class="nav">

        <button onclick="showPage('whatsapp',this)">
            <span class="nav-icon">📱</span>
            WhatsApp
        </button>

        <button onclick="showPage('settings',this)">
            <span class="nav-icon">⚙️</span>
            Settings
        </button>

    </div>

</aside>


<!-- =====================================================
MAIN
===================================================== -->

<main class="main">


<header class="topbar">

    <div style="display:flex;align-items:center">

        <button class="mobile-btn"
                onclick="toggleSidebar()">
            ☰
        </button>

        <div class="top-title">

            <h1 id="pageTitle">
                Dashboard
            </h1>

            <p>
                College Transportation Management System
            </p>

        </div>

    </div>


    <div class="top-actions">

        <button class="icon-btn"
                onclick="location.reload()">
            🔄
        </button>

        <button class="icon-btn"
                onclick="showPageByName('alerts')">
            🔔
        </button>

        <div class="admin">

            <div class="avatar">
                A
            </div>

            <div class="admin-info">

                <strong>
                    Administrator
                </strong>

                <small>
                    Transport Manager
                </small>

            </div>

        </div>

    </div>

</header>


<div class="content">


<!-- =====================================================
DASHBOARD
===================================================== -->

<section class="page active"
         id="dashboard">

    <div class="heading">

        <div>

            <h2>
                Welcome back 👋
            </h2>

            <p>
                Here's your transportation overview.
            </p>

        </div>

        <button class="primary"
                onclick="showPageByName('tracking')">
            📍 Track Fleet
        </button>

    </div>


    <div class="stats">


        <div class="stat blue">

            <div class="stat-icon">
                🚌
            </div>

            <h3>
                {{ stats.buses }}
            </h3>

            <p>
                Total Buses
            </p>

            <small>
                Fleet registered
            </small>

        </div>


        <div class="stat green">

            <div class="stat-icon">
                🟢
            </div>

            <h3>
                {{ stats.active }}
            </h3>

            <p>
                Active Buses
            </p>

            <small>
                Live monitoring
            </small>

        </div>


        <div class="stat orange">

            <div class="stat-icon">
                ⚠️
            </div>

            <h3>
                {{ stats.delayed }}
            </h3>

            <p>
                Delayed
            </p>

            <small>
                Requires attention
            </small>

        </div>


        <div class="stat red">

            <div class="stat-icon">
                🔴
            </div>

            <h3>
                {{ stats.offline }}
            </h3>

            <p>
                Offline
            </p>

            <small>
                Check connection
            </small>

        </div>


        <div class="stat purple">

            <div class="stat-icon">
                🎓
            </div>

            <h3>
                {{ stats.students }}
            </h3>

            <p>
                Students
            </p>

            <small>
                Registered students
            </small>

        </div>


    </div>


    <div class="grid grid-2">


        <div class="card">

            <div class="card-header">

                <h3>
                    Live Fleet Map
                </h3>

                <span>
                    🟢 Live
                </span>

            </div>


            <div class="map">

                <div class="road r1"></div>
                <div class="road r2"></div>
                <div class="road r3"></div>


                {% for bus in buses %}

                    <div class="
                        bus-marker
                        {% if bus.status == 'Delayed' %}
                            delayed
                        {% endif %}

                        {% if bus.status == 'Offline' %}
                            offline
                        {% endif %}

                        m{{ loop.index }}"
                        title="{{ bus.bus_no }}"
                        onclick="busInfo(
                            '{{ bus.bus_no }}',
                            '{{ bus.driver }}',
                            '{{ bus.status }}',
                            '{{ bus.speed }}'
                        )">

                        🚌

                    </div>

                {% endfor %}

            </div>

        </div>


        <div class="card">

            <div class="card-header">

                <h3>
                    Fleet Status
                </h3>

                <span>
                    {{ stats.buses }} buses
                </span>

            </div>


            <div class="card-body">

                <div class="bus-list">

                    {% for bus in buses %}

                    <div class="bus-item">

                        <div class="bus-left">

                            <div class="bus-icon">
                                🚌
                            </div>

                            <div>

                                <strong>
                                    {{ bus.bus_no }}
                                </strong>

                                <small>
                                    {{ bus.driver }}
                                </small>

                            </div>

                        </div>


                        {% if bus.status == "Active" %}

                            <span class="badge success">
                                Active
                            </span>

                        {% elif bus.status == "Delayed" %}

                            <span class="badge warning">
                                Delayed
                            </span>

                        {% else %}

                            <span class="badge danger">
                                Offline
                            </span>

                        {% endif %}

                    </div>

                    {% endfor %}

                </div>

            </div>

        </div>

    </div>


    <br>


    <div class="grid grid-2">


        <div class="card">

            <div class="card-header">

                <h3>
                    Recent Alerts
                </h3>

                <button class="secondary"
                        onclick="showPageByName('alerts')">
                    View All
                </button>

            </div>


            <div class="card-body">

                {% for alert in alerts[:3] %}

                <div class="
                    alert

                    {% if alert.severity == 'Critical' %}
                        alert-critical
                    {% elif alert.severity == 'Warning' %}
                        alert-warning
                    {% else %}
                        alert-info
                    {% endif %}
                ">

                    <div class="alert-icon">

                        {% if alert.severity == "Critical" %}
                            🚨
                        {% elif alert.severity == "Warning" %}
                            ⚠️
                        {% else %}
                            ℹ️
                        {% endif %}

                    </div>

                    <div>

                        <strong>
                            {{ alert.title }}
                        </strong>

                        <p>
                            {{ alert.message }}
                        </p>

                    </div>

                </div>

                {% endfor %}

            </div>

        </div>


        <div class="card">

            <div class="card-header">

                <h3>
                    Student Overview
                </h3>

                <span>
                    Today
                </span>

            </div>


            <div class="card-body">

                <div style="
                    display:flex;
                    justify-content:space-between;
                    align-items:center;
                ">

                    <div>

                        <p style="
                            margin:0;
                            color:#8c97a8;
                            font-size:10px;
                        ">
                            Registered Students
                        </p>

                        <h2 style="margin:7px 0">
                            {{ stats.students }}
                        </h2>

                    </div>

                    <div style="font-size:36px">
                        🎓
                    </div>

                </div>


                <div style="
                    height:9px;
                    background:#edf0f5;
                    border-radius:20px;
                    overflow:hidden;
                ">

                    <div style="
                        width:78%;
                        height:100%;
                        background:
                            linear-gradient(
                                90deg,
                                #635bff,
                                #00c6ff
                            );
                    "></div>

                </div>


                <p style="
                    font-size:9px;
                    color:#8c97a8;
                    margin-bottom:0;
                ">
                    Students connected to transport
                </p>

            </div>

        </div>

    </div>

</section>


<!-- =====================================================
TRACKING
===================================================== -->

<section class="page"
         id="tracking">

    <div class="heading">

        <div>

            <h2>
                Live Bus Tracking 📍
            </h2>

            <p>
                Monitor buses, drivers and locations.
            </p>

        </div>

        <button class="primary"
                onclick="refreshGPS()">
            🔄 Refresh GPS
        </button>

    </div>


    <div class="card">

        <div class="card-header">

            <h3>
                Live Fleet Map
            </h3>

            <span>
                GPS monitoring
            </span>

        </div>


        <div class="map"
             style="height:550px">

            <div class="road r1"></div>
            <div class="road r2"></div>
            <div class="road r3"></div>


            {% for bus in buses %}

            <div class="
                bus-marker
                {% if bus.status == 'Delayed' %}
                    delayed
                {% endif %}

                {% if bus.status == 'Offline' %}
                    offline
                {% endif %}

                m{{ loop.index }}"
                onclick="busInfo(
                    '{{ bus.bus_no }}',
                    '{{ bus.driver }}',
                    '{{ bus.status }}',
                    '{{ bus.speed }}'
                )">

                🚌

            </div>

            {% endfor %}

        </div>

    </div>


    <br>


    <div class="card">

        <div class="table-wrap">

            <table>

                <thead>

                    <tr>
                        <th>BUS</th>
                        <th>DRIVER</th>
                        <th>SPEED</th>
                        <th>PASSENGERS</th>
                        <th>NEXT STOP</th>
                        <th>ETA</th>
                        <th>STATUS</th>
                    </tr>

                </thead>


                <tbody>

                {% for bus in buses %}

                <tr>

                    <td>
                        <strong>
                            {{ bus.bus_no }}
                        </strong>
                    </td>

                    <td>
                        {{ bus.driver }}
                    </td>

                    <td>
                        {{ bus.speed }} km/h
                    </td>

                    <td>
                        {{ bus.passengers }}
                        /
                        {{ bus.capacity }}
                    </td>

                    <td>
                        {{ bus.next_stop }}
                    </td>

                    <td>
                        {{ bus.eta }}
                    </td>

                    <td>

                        {% if bus.status == "Active" %}
                            <span class="badge success">
                                Active
                            </span>
                        {% elif bus.status == "Delayed" %}
                            <span class="badge warning">
                                Delayed
                            </span>
                        {% else %}
                            <span class="badge danger">
                                Offline
                            </span>
                        {% endif %}

                    </td>

                </tr>

                {% endfor %}

                </tbody>

            </table>

        </div>

    </div>

</section>


<!-- =====================================================
STUDENTS
===================================================== -->

<section class="page"
         id="students">

    <div class="heading">

        <div>

            <h2>
                Student Management 🎓
            </h2>

            <p>
                Manage students and their assigned transportation.
            </p>

        </div>

        <button class="primary"
                onclick="addStudent()">
            + Add Student
        </button>

    </div>


    <div class="card">

        <div class="card-header">

            <h3>
                Registered Students
            </h3>

            <input
                class="search"
                id="studentSearch"
                placeholder="🔍 Search student..."
                onkeyup="searchTable(
                    'studentSearch',
                    'studentTable'
                )">

        </div>


        <div class="table-wrap">

            <table id="studentTable">

                <thead>

                    <tr>

                        <th>ID</th>
                        <th>NAME</th>
                        <th>DEPARTMENT</th>
                        <th>YEAR</th>
                        <th>BUS</th>
                        <th>PICKUP STOP</th>
                        <th>PARENT PHONE</th>
                        <th>STATUS</th>
                        <th>ACTION</th>

                    </tr>

                </thead>


                <tbody>

                {% for student in students %}

                <tr>

                    <td>
                        <strong>
                            {{ student.student_id }}
                        </strong>
                    </td>

                    <td>
                        {{ student.name }}
                    </td>

                    <td>
                        {{ student.department }}
                    </td>

                    <td>
                        {{ student.year }}
                    </td>

                    <td>
                        🚌 {{ student.bus_no }}
                    </td>

                    <td>
                        {{ student.pickup_stop }}
                    </td>

                    <td>
                        {{ student.parent_phone }}
                    </td>

                    <td>
                        <span class="badge success">
                            {{ student.status }}
                        </span>
                    </td>

                    <td>

                        <button
                            class="action edit"
                            onclick="editStudent(
                                '{{ student.id }}'
                            )">
                            Edit
                        </button>

                        <button
                            class="action delete"
                            onclick="deleteStudent(
                                '{{ student.id }}'
                            )">
                            Delete
                        </button>

                    </td>

                </tr>

                {% endfor %}

                </tbody>

            </table>

        </div>

    </div>

</section>


<!-- =====================================================
BUSES
===================================================== -->

<section class="page"
         id="buses">

    <div class="heading">

        <div>

            <h2>
                Bus Management 🚌
            </h2>

            <p>
                Manage your complete fleet.
            </p>

        </div>

        <button class="primary"
                onclick="addBus()">
            + Add Bus
        </button>

    </div>


    <div class="card">

        <div class="card-header">

            <h3>
                All Buses
            </h3>

            <input
                class="search"
                id="busSearch"
                placeholder="🔍 Search bus..."
                onkeyup="searchTable(
                    'busSearch',
                    'busTable'
                )">

        </div>


        <div class="table-wrap">

            <table id="busTable">

                <thead>

                    <tr>
                        <th>BUS</th>
                        <th>ROUTE</th>
                        <th>DRIVER</th>
                        <th>CAPACITY</th>
                        <th>PASSENGERS</th>
                        <th>SPEED</th>
                        <th>STATUS</th>
                        <th>ACTION</th>
                    </tr>

                </thead>


                <tbody>

                {% for bus in buses %}

                <tr>

                    <td>
                        <strong>
                            {{ bus.bus_no }}
                        </strong>
                    </td>

                    <td>
                        {{ bus.route }}
                    </td>

                    <td>
                        {{ bus.driver }}
                    </td>

                    <td>
                        {{ bus.capacity }}
                    </td>

                    <td>
                        {{ bus.passengers }}
                    </td>

                    <td>
                        {{ bus.speed }} km/h
                    </td>

                    <td>

                        {% if bus.status == "Active" %}

                        <span class="badge success">
                            Active
                        </span>

                        {% elif bus.status == "Delayed" %}

                        <span class="badge warning">
                            Delayed
                        </span>

                        {% else %}

                        <span class="badge danger">
                            Offline
                        </span>

                        {% endif %}

                    </td>

                    <td>

                        <button
                            class="action edit"
                            onclick="updateBus(
                                '{{ bus.id }}'
                            )">
                            Status
                        </button>

                        <button
                            class="action delete"
                            onclick="deleteBus(
                                '{{ bus.id }}'
                            )">
                            Delete
                        </button>

                    </td>

                </tr>

                {% endfor %}

                </tbody>

            </table>

        </div>

    </div>

</section>


<!-- =====================================================
DRIVERS
===================================================== -->

<section class="page"
         id="drivers">

    <div class="heading">

        <div>

            <h2>
                Driver Management 👨‍✈️
            </h2>

            <p>
                Manage drivers and assigned buses.
            </p>

        </div>

        <button class="primary"
                onclick="addDriver()">
            + Add Driver
        </button>

    </div>


    <div class="grid grid-3">

    {% for driver in drivers %}

        <div class="card">

            <div class="person-card">

                <div class="person-top">

                    <div class="person-avatar">
                        {{ driver.name[0] }}
                    </div>

                    <div>

                        <strong>
                            {{ driver.name }}
                        </strong>

                        <small>
                            🚌 {{ driver.bus_no }}
                        </small>

                    </div>

                </div>


                <div class="person-info">

                    📞 {{ driver.phone }}
                    <br>

                    🪪 {{ driver.license }}
                    <br>

                    Status:
                    {{ driver.status }}

                </div>

            </div>

        </div>

    {% endfor %}

    </div>

</section>


<!-- =====================================================
ROUTES
===================================================== -->

<section class="page"
         id="routes">

    <div class="heading">

        <div>

            <h2>
                Route Management 🛣️
            </h2>

            <p>
                Manage routes and stops.
            </p>

        </div>

        <button class="primary"
                onclick="addRoute()">
            + Add Route
        </button>

    </div>


    <div class="card">

        <div class="table-wrap">

            <table>

                <thead>

                    <tr>
                        <th>ROUTE</th>
                        <th>START</th>
                        <th>DESTINATION</th>
                        <th>STOPS</th>
                        <th>DISTANCE</th>
                        <th>STATUS</th>
                    </tr>

                </thead>


                <tbody>

                {% for route in routes %}

                <tr>

                    <td>
                        <strong>
                            {{ route.name }}
                        </strong>
                    </td>

                    <td>
                        {{ route.start_point }}
                    </td>

                    <td>
                        {{ route.destination }}
                    </td>

                    <td>
                        {{ route.stops }}
                    </td>

                    <td>
                        {{ route.distance }}
                    </td>

                    <td>

                        <span class="badge success">
                            {{ route.status }}
                        </span>

                    </td>

                </tr>

                {% endfor %}

                </tbody>

            </table>

        </div>

    </div>

</section>


<!-- =====================================================
ALERTS
===================================================== -->

<section class="page"
         id="alerts">

    <div class="heading">

        <div>

            <h2>
                Alerts & Notifications 🔔
            </h2>

            <p>
                Important transportation events.
            </p>

        </div>

        <button class="primary"
                onclick="createAlert()">
            + Create Alert
        </button>

    </div>


    {% for alert in alerts %}

    <div class="card"
         style="margin-bottom:11px">

        <div class="card-body">

            <div class="alert
                {% if alert.severity == 'Critical' %}
                    alert-critical
                {% elif alert.severity == 'Warning' %}
                    alert-warning
                {% else %}
                    alert-info
                {% endif %}"
                style="margin:0">

                <div class="alert-icon">

                    {% if alert.severity == "Critical" %}
                        🚨
                    {% elif alert.severity == "Warning" %}
                        ⚠️
                    {% else %}
                        ℹ️
                    {% endif %}

                </div>

                <div style="flex:1">

                    <strong>
                        {{ alert.title }}
                    </strong>

                    <p>
                        {{ alert.message }}
                    </p>

                    <p>
                        {{ alert.created_at }}
                    </p>

                </div>

                <span class="badge
                    {% if alert.severity == 'Critical' %}
                        danger
                    {% elif alert.severity == 'Warning' %}
                        warning
                    {% else %}
                        info
                    {% endif %}
                ">
                    {{ alert.severity }}
                </span>

            </div>

        </div>

    </div>

    {% endfor %}

</section>


<!-- =====================================================
TRIPS
===================================================== -->

<section class="page"
         id="trips">

    <div class="heading">

        <div>

            <h2>
                Trip History 🕘
            </h2>

            <p>
                Transportation trip records.
            </p>

        </div>

        <button class="primary"
                onclick="generateTrip()">
            + Generate Trip
        </button>

    </div>


    <div class="card">

        <div class="table-wrap">

            <table>

                <thead>

                    <tr>
                        <th>BUS</th>
                        <th>ROUTE</th>
                        <th>DRIVER</th>
                        <th>PASSENGERS</th>
                        <th>START</th>
                        <th>END</th>
                        <th>STATUS</th>
                    </tr>

                </thead>


                <tbody>

                {% for trip in trips %}

                <tr>

                    <td>
                        {{ trip.bus_no }}
                    </td>

                    <td>
                        {{ trip.route }}
                    </td>

                    <td>
                        {{ trip.driver }}
                    </td>

                    <td>
                        {{ trip.passengers }}
                    </td>

                    <td>
                        {{ trip.start_time }}
                    </td>

                    <td>
                        {{ trip.end_time }}
                    </td>

                    <td>
                        <span class="badge success">
                            {{ trip.status }}
                        </span>
                    </td>

                </tr>

                {% endfor %}

                </tbody>

            </table>

        </div>

    </div>

</section>


<!-- =====================================================
ANALYTICS
===================================================== -->

<section class="page"
         id="analytics">

    <div class="heading">

        <div>

            <h2>
                Fleet Analytics 📈
            </h2>

            <p>
                Transportation performance overview.
            </p>

        </div>

    </div>


    <div class="stats">

        <div class="stat blue">

            <div class="stat-icon">
                📍
            </div>

            <h3>94%</h3>

            <p>
                On-Time
            </p>

        </div>


        <div class="stat green">

            <div class="stat-icon">
                🚌
            </div>

            <h3>{{ stats.active }}</h3>

            <p>
                Active Fleet
            </p>

        </div>


        <div class="stat orange">

            <div class="stat-icon">
                👨‍✈️
            </div>

            <h3>{{ stats.drivers }}</h3>

            <p>
                Drivers
            </p>

        </div>


        <div class="stat purple">

            <div class="stat-icon">
                🎓
            </div>

            <h3>{{ stats.students }}</h3>

            <p>
                Students
            </p>

        </div>

    </div>


    <div class="grid grid-2">


        <div class="card">

            <div class="card-header">

                <h3>
                    Weekly Trips
                </h3>

                <span>
                    Last 7 days
                </span>

            </div>


            <div class="card-body">

                <div class="chart">

                    <div class="bar"
                         style="height:45%">
                        <span>Mon</span>
                    </div>

                    <div class="bar"
                         style="height:65%">
                        <span>Tue</span>
                    </div>

                    <div class="bar"
                         style="height:52%">
                        <span>Wed</span>
                    </div>

                    <div class="bar"
                         style="height:80%">
                        <span>Thu</span>
                    </div>

                    <div class="bar"
                         style="height:72%">
                        <span>Fri</span>
                    </div>

                    <div class="bar"
                         style="height:38%">
                        <span>Sat</span>
                    </div>

                    <div class="bar"
                         style="height:25%">
                        <span>Sun</span>
                    </div>

                </div>

            </div>

        </div>


        <div class="card">

            <div class="card-header">

                <h3>
                    Fleet Utilization
                </h3>

                <span>
                    Today
                </span>

            </div>


            <div class="card-body">

                <p style="
                    display:flex;
                    justify-content:space-between;
                    font-size:10px;
                ">
                    Active
                    <strong>72%</strong>
                </p>

                <div style="
                    height:9px;
                    background:#edf0f5;
                    border-radius:20px;
                    overflow:hidden;
                ">

                    <div style="
                        width:72%;
                        height:100%;
                        background:#22c55e;
                    "></div>

                </div>


                <p style="
                    display:flex;
                    justify-content:space-between;
                    font-size:10px;
                    margin-top:18px;
                ">
                    Delayed
                    <strong>18%</strong>
                </p>

                <div style="
                    height:9px;
                    background:#edf0f5;
                    border-radius:20px;
                    overflow:hidden;
                ">

                    <div style="
                        width:18%;
                        height:100%;
                        background:#f59e0b;
                    "></div>

                </div>


                <p style="
                    display:flex;
                    justify-content:space-between;
                    font-size:10px;
                    margin-top:18px;
                ">
                    Offline
                    <strong>10%</strong>
                </p>

                <div style="
                    height:9px;
                    background:#edf0f5;
                    border-radius:20px;
                    overflow:hidden;
                ">

                    <div style="
                        width:10%;
                        height:100%;
                        background:#ef4444;
                    "></div>

                </div>

            </div>

        </div>

    </div>

</section>


<!-- =====================================================
WHATSAPP
===================================================== -->

<section class="page"
         id="whatsapp">

    <div class="heading">

        <div>

            <h2>
                WhatsApp Notifications 📱
            </h2>

            <p>
                Configure transportation notification workflows.
            </p>

        </div>

    </div>


    <div class="card">

        <div class="whatsapp-card">

            <div class="whatsapp-icon">
                ☎
            </div>

            <div>

                <h3 style="margin:0">
                    WhatsApp Business Integration
                </h3>

                <p style="
                    color:#7f8a9c;
                    font-size:11px;
                    margin-top:6px;
                ">
                    Ready for official WhatsApp Business API
                    configuration.
                </p>

            </div>

            <div class="integration-status">

                <strong>
                    ● Ready
                </strong>

                <small>
                    API credentials required
                </small>

            </div>

        </div>

    </div>


    <br>


    <div class="grid grid-2">


        <div class="card">

            <div class="card-header">

                <h3>
                    Notification Events
                </h3>

            </div>


            <div class="card-body">

                <div style="
                    display:flex;
                    justify-content:space-between;
                    padding:12px 0;
                    border-bottom:1px solid #edf0f4;
                ">

                    <span style="font-size:11px">
                        🚌 Bus Started
                    </span>

                    <input type="checkbox" checked>

                </div>


                <div style="
                    display:flex;
                    justify-content:space-between;
                    padding:12px 0;
                    border-bottom:1px solid #edf0f4;
                ">

                    <span style="font-size:11px">
                        ⏰ Bus Delayed
                    </span>

                    <input type="checkbox" checked>

                </div>


                <div style="
                    display:flex;
                    justify-content:space-between;
                    padding:12px 0;
                    border-bottom:1px solid #edf0f4;
                ">

                    <span style="font-size:11px">
                        📍 Bus Approaching Stop
                    </span>

                    <input type="checkbox" checked>

                </div>


                <div style="
                    display:flex;
                    justify-content:space-between;
                    padding:12px 0;
                ">

                    <span style="font-size:11px">
                        🚨 Emergency
                    </span>

                    <input type="checkbox" checked>

                </div>

            </div>

        </div>


        <div class="card">

            <div class="card-header">

                <h3>
                    Message Preview
                </h3>

            </div>


            <div class="card-body">

                <div style="
                    background:#e9fbe9;
                    padding:15px;
                    border-radius:13px;
                    font-size:11px;
                    line-height:1.8;
                ">

                    🚌 <strong>SmartBus Update</strong>
                    <br><br>

                    Bus: BUS-101
                    <br>

                    Driver: Rahul Kumar
                    <br>

                    Status: 🟢 Active
                    <br>

                    Next Stop: Main Gate
                    <br>

                    ETA: 5 minutes

                </div>

                <br>

                <button class="primary"
                        onclick="alert('Connect the official WhatsApp Business API credentials to enable real message delivery.')">
                    Configure WhatsApp API
                </button>

            </div>

        </div>

    </div>

</section>


<!-- =====================================================
SETTINGS
===================================================== -->

<section class="page"
         id="settings">

    <div class="heading">

        <div>

            <h2>
                System Settings ⚙️
            </h2>

            <p>
                Configure your SmartBus system.
            </p>

        </div>

    </div>


    <div class="card">

        <div class="card-header">

            <h3>
                General Settings
            </h3>

        </div>


        <div class="card-body">

            <div class="form-grid">

                <div class="form-group">

                    <label>
                        College Name
                    </label>

                    <input
                        value="Smart College">

                </div>


                <div class="form-group">

                    <label>
                        Transport Department
                    </label>

                    <input
                        value="College Transportation">

                </div>


                <div class="form-group">

                    <label>
                        GPS Tracking
                    </label>

                    <select>

                        <option>
                            Enabled
                        </option>

                        <option>
                            Disabled
                        </option>

                    </select>

                </div>


                <div class="form-group">

                    <label>
                        Notifications
                    </label>

                    <select>

                        <option>
                            Enabled
                        </option>

                        <option>
                            Disabled
                        </option>

                    </select>

                </div>

            </div>


            <br>

            <button class="primary"
                    onclick="alert('Settings saved successfully!')">
                Save Settings
            </button>

        </div>

    </div>

</section>


</div>

</main>

</div>


<script>

/* =========================================================
PAGE NAVIGATION
========================================================= */

const pageNames = {
    dashboard: "Dashboard",
    tracking: "Live Tracking",
    students: "Students",
    buses: "Buses",
    drivers: "Drivers",
    routes: "Routes",
    alerts: "Alerts",
    trips: "Trip History",
    analytics: "Analytics",
    whatsapp: "WhatsApp",
    settings: "Settings"
};


function showPage(page, button) {

    document.querySelectorAll(".page")
        .forEach(function(element) {
            element.classList.remove("active");
        });

    const target = document.getElementById(page);

    if (target) {
        target.classList.add("active");
    }

    document.querySelectorAll(".nav button")
        .forEach(function(element) {
            element.classList.remove("active");
        });

    if (button) {
        button.classList.add("active");
    }

    document.getElementById("pageTitle")
        .innerText =
        pageNames[page] || "SmartBus";

    document.getElementById("sidebar")
        .classList.remove("open");

    window.scrollTo({
        top: 0,
        behavior: "smooth"
    });
}


function showPageByName(page) {

    const buttons =
        document.querySelectorAll(".nav button");

    const index = {
        dashboard: 0,
        tracking: 1,
        students: 2,
        buses: 3,
        drivers: 4,
        routes: 5,
        alerts: 6,
        trips: 7,
        analytics: 8,
        whatsapp: 9,
        settings: 10
    };

    showPage(
        page,
        buttons[index[page]]
    );
}


function toggleSidebar() {

    document.getElementById("sidebar")
        .classList.toggle("open");

}


/* =========================================================
BUS INFORMATION
========================================================= */

function busInfo(
    bus,
    driver,
    status,
    speed
) {

    alert(
        "🚌 " + bus +
        "\n\n" +
        "👨‍✈️ Driver: " + driver +
        "\n" +
        "🚦 Status: " + status +
        "\n" +
        "⚡ Speed: " + speed + " km/h"
    );

}


/* =========================================================
TABLE SEARCH
========================================================= */

function searchTable(
    inputId,
    tableId
) {

    const input =
        document.getElementById(inputId);

    const table =
        document.getElementById(tableId);

    if (!input || !table) {
        return;
    }

    const value =
        input.value.toLowerCase();

    const rows =
        table.querySelectorAll("tbody tr");

    rows.forEach(function(row) {

        row.style.display =
            row.innerText
                .toLowerCase()
                .includes(value)
                ? ""
                : "none";

    });

}


/* =========================================================
STUDENT
========================================================= */

function addStudent() {

    const studentId =
        prompt("Student ID:");

    if (!studentId) return;

    const name =
        prompt("Student Name:");

    if (!name) return;

    const department =
        prompt("Department:", "CSE");

    const year =
        prompt("Year:", "1st Year");

    const bus =
        prompt("Assigned Bus:", "BUS-101");

    const stop =
        prompt("Pickup Stop:", "Main Gate");

    const phone =
        prompt("Parent Phone:");

    fetch("/api/students", {

        method: "POST",

        headers: {
            "Content-Type": "application/json"
        },

        body: JSON.stringify({
            student_id: studentId,
            name: name,
            department: department || "",
            year: year || "",
            bus_no: bus || "",
            pickup_stop: stop || "",
            parent_phone: phone || ""
        })

    })
    .then(response => response.json())
    .then(data => {

        if (data.success) {

            alert(
                "Student added successfully!"
            );

            location.reload();

        } else {

            alert(data.message);

        }

    })
    .catch(function() {

        alert(
            "Unable to add student."
        );

    });

}


function editStudent(id) {

    const name =
        prompt("New student name:");

    if (!name) return;

    fetch(
        "/api/students/" + id,
        {
            method: "PUT",

            headers: {
                "Content-Type":
                    "application/json"
            },

            body: JSON.stringify({
                name: name
            })
        }
    )
    .then(response => response.json())
    .then(data => {

        if (data.success) {
            location.reload();
        } else {
            alert(data.message);
        }

    });

}


function deleteStudent(id) {

    if (!confirm(
        "Delete this student?"
    )) {
        return;
    }

    fetch(
        "/api/students/" + id,
        {
            method: "DELETE"
        }
    )
    .then(response => response.json())
    .then(data => {

        if (data.success) {
            location.reload();
        } else {
            alert(data.message);
        }

    });

}


/* =========================================================
BUS
========================================================= */

function addBus() {

    const bus =
        prompt(
            "Bus Number:",
            "BUS-106"
        );

    if (!bus) return;

    const route =
        prompt(
            "Route:",
            "Route A"
        );

    const driver =
        prompt(
            "Driver:",
            "New Driver"
        );

    fetch("/api/buses", {

        method: "POST",

        headers: {
            "Content-Type":
                "application/json"
        },

        body: JSON.stringify({
            bus_no: bus,
            route: route || "",
            driver: driver || ""
        })

    })
    .then(response => response.json())
    .then(data => {

        if (data.success) {

            alert(
                "Bus added successfully!"
            );

            location.reload();

        } else {

            alert(data.message);

        }

    });

}


function updateBus(id) {

    const status =
        prompt(
            "Enter status:\nActive / Delayed / Offline",
            "Active"
        );

    if (!status) return;

    fetch(
        "/api/buses/" + id,
        {
            method: "PUT",

            headers: {
                "Content-Type":
                    "application/json"
            },

            body: JSON.stringify({
                status: status
            })
        }
    )
    .then(response => response.json())
    .then(data => {

        if (data.success) {
            location.reload();
        } else {
            alert(data.message);
        }

    });

}


function deleteBus(id) {

    if (!confirm(
        "Delete this bus?"
    )) {
        return;
    }

    fetch(
        "/api/buses/" + id,
        {
            method: "DELETE"
        }
    )
    .then(response => response.json())
    .then(data => {

        if (data.success) {
            location.reload();
        } else {
            alert(data.message);
        }

    });

}


/* =========================================================
DRIVER
========================================================= */

function addDriver() {

    const name =
        prompt("Driver Name:");

    if (!name) return;

    const phone =
        prompt("Phone Number:");

    fetch("/api/drivers", {

        method: "POST",

        headers: {
            "Content-Type":
                "application/json"
        },

        body: JSON.stringify({
            name: name,
            phone: phone || ""
        })

    })
    .then(response => response.json())
    .then(data => {

        if (data.success) {

            alert(
                "Driver added successfully!"
            );

            location.reload();

        } else {

            alert(data.message);

        }

    });

}


/* =========================================================
ROUTE
========================================================= */

function addRoute() {

    const name =
        prompt(
            "Route Name:",
            "Route F"
        );

    if (!name) return;

    const destination =
        prompt(
            "Destination:"
        );

    if (!destination) return;

    fetch("/api/routes", {

        method: "POST",

        headers: {
            "Content-Type":
                "application/json"
        },

        body: JSON.stringify({
            name: name,
            destination: destination
        })

    })
    .then(response => response.json())
    .then(data => {

        if (data.success) {

            alert(
                "Route added successfully!"
            );

            location.reload();

        } else {

            alert(data.message);

        }

    });

}


/* =========================================================
ALERT
========================================================= */

function createAlert() {

    const title =
        prompt("Alert title:");

    if (!title) return;

    const message =
        prompt("Alert message:");

    if (!message) return;

    fetch("/api/alerts", {

        method: "POST",

        headers: {
            "Content-Type":
                "application/json"
        },

        body: JSON.stringify({
            title: title,
            message: message
        })

    })
    .then(response => response.json())
    .then(data => {

        if (data.success) {

            alert(
                "Alert created!"
            );

            location.reload();

        }

    });

}


/* =========================================================
TRIP
========================================================= */

function generateTrip() {

    fetch(
        "/api/trips",
        {
            method: "POST"
        }
    )
    .then(response => response.json())
    .then(data => {

        if (data.success) {

            alert(
                "Trip generated successfully!"
            );

            location.reload();

        } else {

            alert(data.message);

        }

    });

}


/* =========================================================
GPS
========================================================= */

function refreshGPS() {

    fetch("/api/buses")
        .then(response => response.json())
        .then(function(data) {

            alert(
                "GPS service checked.\n\n" +
                data.length +
                " buses registered."
            );

        })
        .catch(function() {

            alert(
                "GPS service is currently unavailable."
            );

        });

}


/* =========================================================
AUTO MAP MOVEMENT DEMO
========================================================= */

setInterval(function() {

    document
        .querySelectorAll(".bus-marker")
        .forEach(function(bus) {

            const x =
                Math.random() * 4 - 2;

            const y =
                Math.random() * 4 - 2;

            bus.style.transform =
                "translate(" +
                x +
                "px," +
                y +
                "px)";

        });

}, 3000);

</script>


</body>

</html>
"""


# ============================================================
# MAIN PAGE
# ============================================================

@app.route("/")
def home():

    data = get_all_data()

    return render_template_string(
        HTML,

        buses=data[0],
        students=data[1],
        drivers=data[2],
        routes=data[3],
        alerts=data[4],
        trips=data[5],
        stats=data[6]
    )


# ============================================================
# BUS APIs
# ============================================================

@app.route("/api/buses", methods=["GET"])
def api_get_buses():

    connection = db()

    buses = connection.execute(
        "SELECT * FROM buses ORDER BY id"
    ).fetchall()

    connection.close()

    return jsonify([
        dict(bus)
        for bus in buses
    ])


@app.route("/api/buses", methods=["POST"])
def api_add_bus():

    data = request.get_json(silent=True) or {}

    bus_no = str(
        data.get("bus_no", "")
    ).strip()

    if not bus_no:

        return jsonify({
            "success": False,
            "message": "Bus number is required."
        })


    connection = db()

    try:

        connection.execute("""
            INSERT INTO buses
            (
                bus_no,
                route,
                driver,
                status
            )
            VALUES (?, ?, ?, 'Active')
        """, (
            bus_no,
            data.get("route", ""),
            data.get("driver", "")
        ))

        connection.commit()

    except sqlite3.IntegrityError:

        connection.close()

        return jsonify({
            "success": False,
            "message": "That bus number already exists."
        })

    connection.close()

    return jsonify({
        "success": True
    })


@app.route("/api/buses/<int:bus_id>", methods=["PUT"])
def api_update_bus(bus_id):

    data = request.get_json(silent=True) or {}

    status = data.get(
        "status",
        "Active"
    )

    if status not in [
        "Active",
        "Delayed",
        "Offline"
    ]:

        return jsonify({
            "success": False,
            "message": "Invalid status."
        })


    connection = db()

    connection.execute(
        """
        UPDATE buses
        SET status=?
        WHERE id=?
        """,
        (
            status,
            bus_id
        )
    )

    connection.commit()
    connection.close()

    return jsonify({
        "success": True
    })


@app.route("/api/buses/<int:bus_id>", methods=["DELETE"])
def api_delete_bus(bus_id):

    connection = db()

    connection.execute(
        "DELETE FROM buses WHERE id=?",
        (bus_id,)
    )

    connection.commit()
    connection.close()

    return jsonify({
        "success": True
    })


# ============================================================
# LIVE GPS API
# ============================================================

@app.route("/api/location", methods=["POST"])
def update_location():

    data = request.get_json(silent=True) or {}

    bus_no = data.get("bus_no")

    if not bus_no:

        return jsonify({
            "success": False,
            "message": "bus_no is required."
        }), 400


    try:

        latitude = float(
            data.get("latitude")
        )

        longitude = float(
            data.get("longitude")
        )

        speed = int(
            data.get("speed", 0)
        )

    except (
        TypeError,
        ValueError
    ):

        return jsonify({
            "success": False,
            "message": "Invalid GPS data."
        }), 400


    now = datetime.now().strftime(
        "%d-%m-%Y %H:%M:%S"
    )

    connection = db()

    cursor = connection.execute("""
        UPDATE buses
        SET
            latitude=?,
            longitude=?,
            speed=?,
            status='Active',
            last_update=?
        WHERE bus_no=?
    """, (
        latitude,
        longitude,
        speed,
        now,
        bus_no
    ))

    connection.commit()

    updated = cursor.rowcount

    connection.close()

    if updated == 0:

        return jsonify({
            "success": False,
            "message": "Bus not found."
        }), 404

    return jsonify({
        "success": True,
        "message": "Location updated."
    })


# ============================================================
# STUDENT APIs
# ============================================================

@app.route("/api/students", methods=["POST"])
def api_add_student():

    data = request.get_json(silent=True) or {}

    student_id = str(
        data.get("student_id", "")
    ).strip()

    name = str(
        data.get("name", "")
    ).strip()

    if not student_id or not name:

        return jsonify({
            "success": False,
            "message": "Student ID and name are required."
        })


    connection = db()

    try:

        connection.execute("""
            INSERT INTO students
            (
                student_id,
                name,
                department,
                year,
                bus_no,
                pickup_stop,
                parent_phone,
                status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, 'Active')
        """, (
            student_id,
            name,
            data.get("department", ""),
            data.get("year", ""),
            data.get("bus_no", ""),
            data.get("pickup_stop", ""),
            data.get("parent_phone", "")
        ))

        connection.commit()

    except sqlite3.IntegrityError:

        connection.close()

        return jsonify({
            "success": False,
            "message": "That Student ID already exists."
        })


    connection.close()

    return jsonify({
        "success": True
    })


@app.route("/api/students/<int:student_id>", methods=["PUT"])
def api_update_student(student_id):

    data = request.get_json(silent=True) or {}

    name = str(
        data.get("name", "")
    ).strip()

    if not name:

        return jsonify({
            "success": False,
            "message": "Name is required."
        })


    connection = db()

    connection.execute("""
        UPDATE students
        SET name=?
        WHERE id=?
    """, (
        name,
        student_id
    ))

    connection.commit()
    connection.close()

    return jsonify({
        "success": True
    })


@app.route("/api/students/<int:student_id>", methods=["DELETE"])
def api_delete_student(student_id):

    connection = db()

    connection.execute(
        "DELETE FROM students WHERE id=?",
        (student_id,)
    )

    connection.commit()
    connection.close()

    return jsonify({
        "success": True
    })


# ============================================================
# DRIVER API
# ============================================================

@app.route("/api/drivers", methods=["POST"])
def api_add_driver():

    data = request.get_json(silent=True) or {}

    name = str(
        data.get("name", "")
    ).strip()

    if not name:

        return jsonify({
            "success": False,
            "message": "Driver name is required."
        })


    connection = db()

    connection.execute("""
        INSERT INTO drivers
        (
            name,
            phone,
            license,
            bus_no,
            status
        )
        VALUES (?, ?, '', '', 'Available')
    """, (
        name,
        data.get("phone", "")
    ))

    connection.commit()
    connection.close()

    return jsonify({
        "success": True
    })


# ============================================================
# ROUTE API
# ============================================================

@app.route("/api/routes", methods=["POST"])
def api_add_route():

    data = request.get_json(silent=True) or {}

    name = str(
        data.get("name", "")
    ).strip()

    destination = str(
        data.get("destination", "")
    ).strip()

    if not name or not destination:

        return jsonify({
            "success": False,
            "message": "Route name and destination are required."
        })


    connection = db()

    connection.execute("""
        INSERT INTO routes
        (
            name,
            start_point,
            destination,
            stops,
            distance,
            status
        )
        VALUES (?, 'College', ?, 0, '--', 'Active')
    """, (
        name,
        destination
    ))

    connection.commit()
    connection.close()

    return jsonify({
        "success": True
    })


# ============================================================
# ALERT API
# ============================================================

@app.route("/api/alerts", methods=["POST"])
def api_add_alert():

    data = request.get_json(silent=True) or {}

    title = str(
        data.get("title", "")
    ).strip()

    message = str(
        data.get("message", "")
    ).strip()

    if not title or not message:

        return jsonify({
            "success": False,
            "message": "Title and message are required."
        })


    connection = db()

    connection.execute("""
        INSERT INTO alerts
        (
            title,
            message,
            severity,
            bus_no,
            created_at
        )
        VALUES (?, ?, 'Info', '', ?)
    """, (
        title,
        message,
        datetime.now().strftime(
            "%d-%m-%Y %H:%M"
        )
    ))

    connection.commit()
    connection.close()

    return jsonify({
        "success": True
    })


# ============================================================
# TRIP API
# ============================================================

@app.route("/api/trips", methods=["POST"])
def api_add_trip():

    connection = db()

    bus = connection.execute("""
        SELECT *
        FROM buses
        WHERE status='Active'
        LIMIT 1
    """).fetchone()

    if not bus:

        connection.close()

        return jsonify({
            "success": False,
            "message": "No active bus available."
        })


    now = datetime.now().strftime(
        "%H:%M"
    )

    connection.execute("""
        INSERT INTO trips
        (
            bus_no,
            route,
            driver,
            passengers,
            start_time,
            end_time,
            status
        )
        VALUES (?, ?, ?, ?, ?, ?, 'Completed')
    """, (
        bus["bus_no"],
        bus["route"],
        bus["driver"],
        bus["passengers"],
        now,
        now
    ))

    connection.commit()
    connection.close()

    return jsonify({
        "success": True
    })


# ============================================================
# HEALTH CHECK
# ============================================================

@app.route("/health")
def health():

    return jsonify({
        "status": "ok",
        "database": os.path.exists(DB_FILE)
    })


# ============================================================
# START
# ============================================================

if __name__ == "__main__":

    init_database()

    print()
    print("=" * 60)
    print("        🚌 SMARTBUS COLLEGE TRANSPORT")
    print("=" * 60)
    print()
    print("Dashboard:")
    print("http://127.0.0.1:5000")
    print()
    print("Health check:")
    print("http://127.0.0.1:5000/health")
    print()
    print("GPS API:")
    print("POST /api/location")
    print()
    print("Database:")
    print(DB_FILE)
    print()
    print("Press CTRL+C to stop.")
    print("=" * 60)
    print()

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False,
        threaded=True
    )