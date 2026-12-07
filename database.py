import sqlite3
import os
import random
import string
from datetime import datetime, timedelta

DB_PATH = os.path.join(os.path.dirname(__file__), "stationery.db")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def generate_order_token():
    random_digits = ''.join(random.choices(string.digits, k=4))
    return f"PRN-{random_digits}"

def init_db():
    conn = get_db()
    cursor = conn.cursor()

    # Settings table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS settings (
        key TEXT PRIMARY KEY,
        value TEXT
    )
    """)

    # Orders table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        token TEXT UNIQUE NOT NULL,
        customer_name TEXT NOT NULL,
        customer_phone TEXT NOT NULL,
        customer_email TEXT,
        filename TEXT NOT NULL,
        stored_filename TEXT NOT NULL,
        file_size_kb REAL DEFAULT 0,
        page_count INTEGER DEFAULT 1,
        paper_size TEXT DEFAULT 'A4',
        color_mode TEXT DEFAULT 'bw',
        print_sides TEXT DEFAULT 'single',
        copies INTEGER DEFAULT 1,
        page_range TEXT DEFAULT 'all',
        binding TEXT DEFAULT 'none',
        delivery_type TEXT DEFAULT 'pickup',
        delivery_address TEXT DEFAULT '',
        print_cost REAL DEFAULT 0.0,
        delivery_fee REAL DEFAULT 0.0,
        total_amount REAL DEFAULT 0.0,
        payment_method TEXT DEFAULT 'cod',
        payment_status TEXT DEFAULT 'pending',
        order_status TEXT DEFAULT 'pending',
        notes TEXT DEFAULT '',
        created_at TEXT NOT NULL
    )
    """)

    # Default Settings for Client: Meera Stationary
    default_settings = {
        "shop_name": "Meera Stationary & Photocopy Centre",
        "shop_phone": "+91 98765 43210",
        "shop_address": "Near College Main Gate, University Road",
        "price_bw_a4": "2.00",
        "price_color_a4": "10.00",
        "price_bw_a3": "5.00",
        "price_color_a3": "20.00",
        "duplex_discount_percent": "15",
        "price_binding_staple": "5.00",
        "price_binding_spiral": "35.00",
        "delivery_fee": "30.00",
        "upi_id": "meerastationary@upi",
        "shop_status": "open"
    }

    for key, val in default_settings.items():
        cursor.execute("INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)", (key, val))

    # Check if sample orders exist; if not, seed realistic sample orders for SE demo
    cursor.execute("SELECT COUNT(*) FROM orders")
    count = cursor.fetchone()[0]
    if count == 0:
        now = datetime.now()
        samples = [
            (
                "PRN-4102", "Rahul Sharma", "9823456781", "rahul.s@college.edu",
                "SE_Unit1_Notes.pdf", "sample_se_notes.pdf", 450.5,
                15, "A4", "bw", "double", 2, "all", "staple",
                "pickup", "", 51.0, 0.0, 61.0,
                "cod", "pending", "pending", "Please staple top-left corner",
                (now - timedelta(minutes=15)).strftime("%Y-%m-%d %H:%M:%S")
            ),
            (
                "PRN-6589", "Ananya Verma", "9711223344", "ananya.v@gmail.com",
                "Final_Project_Report_Cover.pdf", "sample_report_cover.pdf", 1250.0,
                30, "A4", "color", "single", 1, "all", "spiral",
                "delivery", "Room 304, Kaveri Girls Hostel, Campus", 300.0, 30.0, 365.0,
                "upi", "paid", "printing", "Front transparent plastic cover for spiral",
                (now - timedelta(minutes=45)).strftime("%Y-%m-%d %H:%M:%S")
            ),
            (
                "PRN-8821", "Prof. K. Mehta", "9899001122", "kmehta@cs.univ.edu",
                "Midsem_Question_Paper_Draft.pdf", "sample_midsem.pdf", 320.0,
                4, "A4", "bw", "single", 45, "all", "none",
                "pickup", "", 360.0, 0.0, 360.0,
                "cod", "pending", "ready", "Confidential departmental copies",
                (now - timedelta(hours=2)).strftime("%Y-%m-%d %H:%M:%S")
            ),
            (
                "PRN-2347", "Vikram Patel", "9845112233", "vikram.p@gmail.com",
                "Lab_Manual_DBMS.pdf", "sample_dbms.pdf", 890.0,
                24, "A4", "bw", "double", 1, "all", "spiral",
                "delivery", "Flat 201, Green View Apts, Near Market", 40.8, 30.0, 105.8,
                "upi", "paid", "completed", "Delivered successfully",
                (now - timedelta(hours=5)).strftime("%Y-%m-%d %H:%M:%S")
            )
        ]

        cursor.executemany("""
        INSERT INTO orders (
            token, customer_name, customer_phone, customer_email,
            filename, stored_filename, file_size_kb,
            page_count, paper_size, color_mode, print_sides, copies, page_range, binding,
            delivery_type, delivery_address, print_cost, delivery_fee, total_amount,
            payment_method, payment_status, order_status, notes, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, samples)

    conn.commit()
    conn.close()

def get_settings():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT key, value FROM settings")
    rows = cursor.fetchall()
    conn.close()
    return {row["key"]: row["value"] for row in rows}

def update_settings(settings_dict):
    conn = get_db()
    cursor = conn.cursor()
    for key, value in settings_dict.items():
        cursor.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (key, str(value)))
    conn.commit()
    conn.close()

def calculate_price(page_count, paper_size, color_mode, print_sides, copies, binding, delivery_type, settings=None):
    if settings is None:
        settings = get_settings()

    # Base page rate
    if paper_size == "A3":
        rate = float(settings.get("price_color_a3", 20.0)) if color_mode == "color" else float(settings.get("price_bw_a3", 5.0))
    else:  # A4, Legal, etc.
        rate = float(settings.get("price_color_a4", 10.0)) if color_mode == "color" else float(settings.get("price_bw_a4", 2.0))

    # Base print cost per copy
    raw_print_cost = page_count * rate
    
    # Duplex discount if double sided (e.g. saves paper)
    if print_sides == "double" and page_count > 1:
        discount = float(settings.get("duplex_discount_percent", 15)) / 100.0
        raw_print_cost = raw_print_cost * (1.0 - discount)

    total_print_cost = raw_print_cost * copies

    # Binding cost
    binding_cost = 0.0
    if binding == "staple":
        binding_cost = float(settings.get("price_binding_staple", 5.0)) * copies
    elif binding == "spiral":
        binding_cost = float(settings.get("price_binding_spiral", 35.0)) * copies

    # Delivery fee
    delivery_fee = float(settings.get("delivery_fee", 30.0)) if delivery_type == "delivery" else 0.0

    grand_total = round(total_print_cost + binding_cost + delivery_fee, 2)
    return {
        "page_rate": rate,
        "print_cost": round(total_print_cost, 2),
        "binding_cost": round(binding_cost, 2),
        "delivery_fee": round(delivery_fee, 2),
        "total_amount": grand_total
    }
