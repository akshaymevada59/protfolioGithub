import os
import shutil
import uuid
from datetime import datetime
from typing import Optional
from fastapi import FastAPI, Request, Form, File, UploadFile, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pypdf import PdfReader

import database

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOADS_DIR = os.path.join(BASE_DIR, "uploads")
STATIC_DIR = os.path.join(BASE_DIR, "static")
TEMPLATES_DIR = os.path.join(BASE_DIR, "templates")

os.makedirs(UPLOADS_DIR, exist_ok=True)
os.makedirs(STATIC_DIR, exist_ok=True)

app = FastAPI(title="Meera Stationary - Online Print & Pre-Order Portal")

# Mount static and templates
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
templates = Jinja2Templates(directory=TEMPLATES_DIR)

# Initialize database on startup
@app.on_event("startup")
def startup_event():
    database.init_db()

# --- Page Routes ---

@app.get("/", response_class=HTMLResponse)
async def customer_portal(request: Request):
    settings = database.get_settings()
    return templates.TemplateResponse(request=request, name="index.html", context={"settings": settings})

@app.get("/track", response_class=HTMLResponse)
async def track_page(request: Request, token: Optional[str] = None):
    settings = database.get_settings()
    return templates.TemplateResponse(request=request, name="track.html", context={"settings": settings, "initial_token": token or ""})

@app.get("/track/{token}", response_class=HTMLResponse)
async def track_with_token(request: Request, token: str):
    settings = database.get_settings()
    return templates.TemplateResponse(request=request, name="track.html", context={"settings": settings, "initial_token": token})

@app.get("/admin", response_class=HTMLResponse)
async def admin_portal(request: Request):
    settings = database.get_settings()
    return templates.TemplateResponse(request=request, name="admin.html", context={"settings": settings})

@app.get("/se-docs", response_class=HTMLResponse)
async def se_docs(request: Request):
    return templates.TemplateResponse(request=request, name="se_docs.html", context={})

@app.get("/poster", response_class=HTMLResponse)
async def poster_page(request: Request):
    poster_path = os.path.join(BASE_DIR, "poster.html")
    if os.path.exists(poster_path):
        with open(poster_path, "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    return HTMLResponse(content="<h1>Poster file not found</h1>", status_code=404)

# --- API Endpoints ---

@app.get("/api/settings")
async def get_settings():
    return database.get_settings()

@app.post("/api/settings")
async def update_settings(request: Request):
    data = await request.json()
    database.update_settings(data)
    return {"status": "success", "message": "Settings updated successfully"}

@app.post("/api/analyze-file")
async def analyze_file(file: UploadFile = File(...)):
    """Automatically detects page count and size of uploaded file without submitting order"""
    filename = file.filename
    ext = os.path.splitext(filename)[1].lower()
    
    # Save to a temp file to analyze
    temp_path = os.path.join(UPLOADS_DIR, f"temp_{uuid.uuid4().hex}_{filename}")
    with open(temp_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    size_kb = round(os.path.getsize(temp_path) / 1024, 1)
    page_count = 1

    if ext == ".pdf":
        try:
            reader = PdfReader(temp_path)
            page_count = len(reader.pages)
        except Exception:
            page_count = 1
    elif ext in [".jpg", ".jpeg", ".png", ".webp"]:
        page_count = 1
    elif ext in [".docx", ".doc", ".pptx", ".ppt"]:
        # Standard placeholder for office docs
        page_count = 5

    # Clean up temp file
    try:
        os.remove(temp_path)
    except Exception:
        pass

    return {
        "filename": filename,
        "extension": ext,
        "size_kb": size_kb,
        "page_count": max(1, page_count)
    }

@app.post("/api/calculate")
async def calculate_quote(request: Request):
    data = await request.json()
    page_count = int(data.get("page_count", 1))
    paper_size = data.get("paper_size", "A4")
    color_mode = data.get("color_mode", "bw")
    print_sides = data.get("print_sides", "single")
    copies = int(data.get("copies", 1))
    binding = data.get("binding", "none")
    delivery_type = data.get("delivery_type", "pickup")
    
    quote = database.calculate_price(page_count, paper_size, color_mode, print_sides, copies, binding, delivery_type)
    return quote

@app.post("/api/orders")
async def create_order(
    file: UploadFile = File(...),
    customer_name: str = Form(...),
    customer_phone: str = Form(...),
    customer_email: Optional[str] = Form(""),
    paper_size: str = Form("A4"),
    color_mode: str = Form("bw"),
    print_sides: str = Form("single"),
    copies: int = Form(1),
    page_range: str = Form("all"),
    binding: str = Form("none"),
    delivery_type: str = Form("pickup"),
    delivery_address: Optional[str] = Form(""),
    payment_method: str = Form("cod"),
    notes: Optional[str] = Form("")
):
    # Save the file securely
    orig_filename = file.filename
    ext = os.path.splitext(orig_filename)[1].lower()
    token = database.generate_order_token()
    stored_filename = f"{token}_{uuid.uuid4().hex[:6]}{ext}"
    dest_path = os.path.join(UPLOADS_DIR, stored_filename)

    with open(dest_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    file_size_kb = round(os.path.getsize(dest_path) / 1024, 1)

    # Determine page count
    page_count = 1
    if ext == ".pdf":
        try:
            reader = PdfReader(dest_path)
            page_count = len(reader.pages)
        except Exception:
            page_count = 1
    elif ext in [".docx", ".doc", ".pptx"]:
        page_count = 5  # Reasonable default estimate if not PDF

    # Calculate pricing
    quote = database.calculate_price(page_count, paper_size, color_mode, print_sides, copies, binding, delivery_type)

    conn = database.get_db()
    cursor = conn.cursor()
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    payment_status = "paid" if payment_method == "upi" else "pending"

    cursor.execute("""
    INSERT INTO orders (
        token, customer_name, customer_phone, customer_email,
        filename, stored_filename, file_size_kb,
        page_count, paper_size, color_mode, print_sides, copies, page_range, binding,
        delivery_type, delivery_address, print_cost, delivery_fee, total_amount,
        payment_method, payment_status, order_status, notes, created_at
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        token, customer_name, customer_phone, customer_email or "",
        orig_filename, stored_filename, file_size_kb,
        page_count, paper_size, color_mode, print_sides, copies, page_range, binding,
        delivery_type, delivery_address or "", quote["print_cost"], quote["delivery_fee"], quote["total_amount"],
        payment_method, payment_status, "pending", notes or "", created_at
    ))
    conn.commit()
    conn.close()

    return {
        "status": "success",
        "token": token,
        "total_amount": quote["total_amount"],
        "delivery_type": delivery_type,
        "payment_method": payment_method,
        "message": "Order placed successfully!"
    }

@app.get("/api/orders")
async def list_orders(status: Optional[str] = None):
    conn = database.get_db()
    cursor = conn.cursor()
    if status and status != "all":
        cursor.execute("SELECT * FROM orders WHERE order_status = ? ORDER BY id DESC", (status,))
    else:
        cursor.execute("SELECT * FROM orders ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

@app.get("/api/orders/{token}")
async def get_order_by_token(token: str):
    conn = database.get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM orders WHERE token = ? OR id = ?", (token, token))
    row = cursor.fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Order not found")
    return dict(row)

@app.get("/api/orders/{token}/slip", response_class=HTMLResponse)
async def print_order_slip(token: str):
    conn = database.get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM orders WHERE token = ?", (token,))
    row = cursor.fetchone()
    settings = database.get_settings()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Order not found")
    
    order = dict(row)
    slip_html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Slip #{order['token']}</title>
    <style>
        body {{ font-family: monospace; font-size: 13px; width: 300px; margin: 15px auto; padding: 10px; border: 1px dashed #333; }}
        .center {{ text-align: center; }}
        .bold {{ font-weight: bold; }}
        .token {{ font-size: 22px; font-weight: 900; margin: 8px 0; padding: 4px; border: 2px solid #000; text-align: center; }}
        hr {{ border: none; border-top: 1px dashed #666; margin: 8px 0; }}
        .row {{ display: flex; justify-content: space-between; margin: 3px 0; }}
        @media print {{
            body {{ width: 100%; border: none; margin: 0; padding: 0; }}
            .no-print {{ display: none; }}
        }}
    </style>
</head>
<body>
    <div class="center bold" style="font-size:16px;">{settings.get('shop_name', 'Meera Stationary & Photocopy Centre')}</div>
    <div class="center" style="font-size:11px;">{settings.get('shop_address', 'College Market')}</div>
    <div class="center" style="font-size:11px;">Tel: {settings.get('shop_phone', '')}</div>
    <hr>
    <div class="token">{order['token']}</div>
    <div class="row"><span>Date:</span><span>{order['created_at']}</span></div>
    <div class="row"><span>Customer:</span><span class="bold">{order['customer_name']}</span></div>
    <div class="row"><span>Phone:</span><span>{order['customer_phone']}</span></div>
    <hr>
    <div class="bold" style="margin-bottom:4px;">Print Job Details:</div>
    <div class="row"><span>File:</span><span class="bold" style="max-width:180px; overflow:hidden; text-overflow:ellipsis;">{order['filename']}</span></div>
    <div class="row"><span>Specs:</span><span>{order['paper_size']} • {order['color_mode'].upper()}</span></div>
    <div class="row"><span>Sides:</span><span>{'Double-Sided' if order['print_sides'] == 'double' else 'Single-Sided'}</span></div>
    <div class="row"><span>Pages x Copies:</span><span class="bold">{order['page_count']} pgs × {order['copies']} copies</span></div>
    <div class="row"><span>Binding:</span><span>{order['binding'].title()}</span></div>
    <hr>
    <div class="row"><span>Fulfillment:</span><span class="bold">{'Delivery' if order['delivery_type'] == 'delivery' else 'Store Pickup'}</span></div>
    {f"<div style='font-size:11px; margin:2px 0;'><b>Addr:</b> {order['delivery_address']}</div>" if order['delivery_type'] == 'delivery' else ''}
    <hr>
    <div class="row" style="font-size:15px; font-weight:bold;">
        <span>TOTAL DUE:</span>
        <span>₹{order['total_amount']:.2f}</span>
    </div>
    <div class="row" style="font-size:12px; margin-top:2px;">
        <span>Payment:</span>
        <span class="bold">{order['payment_method'].upper()} ({order['payment_status'].upper()})</span>
    </div>
    <hr>
    <div class="center" style="font-size:11px; margin-top:10px;">Attach this slip to the printed package.</div>
    <div class="no-print center" style="margin-top:15px;">
        <button onclick="window.print()" style="padding:6px 14px; font-weight:bold; cursor:pointer;">Print Slip</button>
    </div>
    <script>window.onload = function() {{ window.print(); }};</script>
</body>
</html>"""
    return HTMLResponse(content=slip_html)

@app.post("/api/orders/{token}/status")
async def update_order_status(token: str, request: Request):
    data = await request.json()
    new_status = data.get("order_status")
    payment_status = data.get("payment_status")
    
    conn = database.get_db()
    cursor = conn.cursor()
    
    if payment_status:
        cursor.execute("UPDATE orders SET order_status = ?, payment_status = ? WHERE token = ?", (new_status, payment_status, token))
    else:
        cursor.execute("UPDATE orders SET order_status = ? WHERE token = ?", (new_status, token))
        
    conn.commit()
    conn.close()
    return {"status": "success", "token": token, "new_status": new_status}

@app.get("/api/files/{token}")
async def get_order_file(token: str):
    conn = database.get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT filename, stored_filename FROM orders WHERE token = ?", (token,))
    row = cursor.fetchone()
    conn.close()
    
    if not row:
        raise HTTPException(status_code=404, detail="Order not found")
        
    file_path = os.path.join(UPLOADS_DIR, row["stored_filename"])
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found on disk")
        
    return FileResponse(file_path, filename=row["filename"])

@app.get("/api/stats")
async def get_dashboard_stats():
    conn = database.get_db()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM orders")
    total_orders = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM orders WHERE order_status = 'pending'")
    pending_orders = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM orders WHERE order_status = 'printing'")
    printing_orders = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM orders WHERE order_status = 'ready'")
    ready_orders = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM orders WHERE order_status = 'completed'")
    completed_orders = cursor.fetchone()[0]

    cursor.execute("SELECT SUM(total_amount) FROM orders WHERE payment_status = 'paid' OR order_status = 'completed'")
    revenue_row = cursor.fetchone()[0]
    total_revenue = round(revenue_row, 2) if revenue_row else 0.0

    conn.close()
    return {
        "total_orders": total_orders,
        "pending_orders": pending_orders,
        "printing_orders": printing_orders,
        "ready_orders": ready_orders,
        "completed_orders": completed_orders,
        "total_revenue": total_revenue
    }

if __name__ == "__main__":
    import uvicorn
    print("Starting Meera Stationary Portal Server on http://localhost:8000 ...")
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
