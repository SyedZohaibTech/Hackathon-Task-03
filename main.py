from PIL import Image
import pytesseract
import os
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

# direct tesseract path
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"




import os
import re
import sqlite3
from datetime import datetime
from PIL import Image
import pytesseract
import pandas as pd
import matplotlib.pyplot as plt

if not os.path.exists("receipts"):
    os.makedirs("receipts")
if not os.path.exists("database"):
    os.makedirs("database")
if not os.path.exists("reports"):
    os.makedirs("reports")

conn = sqlite3.connect("database/expenses.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS receipts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT,
    item TEXT,
    price REAL,
    vendor TEXT
)
""")
conn.commit()

def extract_text(image_path):
    img = Image.open(image_path)
    return pytesseract.image_to_string(img)

def parse_receipt(text):
    total_match = re.search(r'(total|amount|grand total)[^\d]*([\d]+\.\d{2})', text, re.IGNORECASE)
    total = float(total_match.group(2)) if total_match else 0.0

    date_match = re.search(r'(\d{4}[-/]\d{2}[-/]\d{2})', text)
    date = date_match.group(1) if date_match else datetime.today().strftime("%Y-%m-%d")

    lines = [l.strip() for l in text.split("\n") if l.strip()]
    vendor = lines[0] if lines else "Unknown"

    return date, total, vendor

def save_receipt(date, total, vendor):
    cursor.execute(
        "INSERT INTO receipts (date, item, price, vendor) VALUES (?, ?, ?, ?)",
        (date, "Purchase", total, vendor)
    )
    conn.commit()

def generate_report():
    df = pd.read_sql("SELECT * FROM receipts", conn)
    if df.empty:
        print("No receipts found.")
        return

    df["date"] = pd.to_datetime(df["date"])
    monthly = df.groupby(df["date"].dt.to_period("M"))["price"].sum()

    plt.figure(figsize=(10,5))
    monthly.plot(kind="bar")
    plt.title("Monthly Spending")
    plt.xlabel("Month")
    plt.ylabel("Total")
    plt.tight_layout()
    plt.savefig("reports/monthly_spending.png")
    plt.show()

def main():
    files = os.listdir("receipts")
    for f in files:
        if f.lower().endswith((".jpg", ".png")):
            path = os.path.join("receipts", f)
            text = extract_text(path)
            date, total, vendor = parse_receipt(text)
            save_receipt(date, total, vendor)
            print(f, "->", date, total, vendor)

    generate_report()
    conn.close()

main()
