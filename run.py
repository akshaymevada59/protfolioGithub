import os
import sys
import webbrowser
import time
import threading

def open_browser():
    time.sleep(1.2)
    print("\nOpening Meera Stationary Portal in your browser (http://localhost:8000)...")
    webbrowser.open("http://localhost:8000")

if __name__ == "__main__":
    current_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(current_dir)
    sys.path.insert(0, current_dir)

    import uvicorn
    import database
    
    # Initialize database and sample records
    database.init_db()
    
    print("=" * 65)
    print("  MEERA STATIONARY & PHOTOCOPY CENTRE")
    print("  Online Print Pre-Order & Hyperlocal Delivery Portal")
    print("  Client Case Study - Software Engineering (SE) Subject Project")
    print("=" * 65)
    print("  Customer Pre-Order Portal : http://localhost:8000")
    print("  Meera Staff Dashboard    : http://localhost:8000/admin")
    print("  Order Tracking Page      : http://localhost:8000/track")
    print("  SE Project Documentation : http://localhost:8000/se-docs")
    print("  Printable Project Poster : http://localhost:8000/poster")
    print("=" * 65)
    print("Press Ctrl+C to stop the server.\n")

    # Start browser in background thread
    threading.Thread(target=open_browser, daemon=True).start()

    # Launch ASGI server
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=False)
