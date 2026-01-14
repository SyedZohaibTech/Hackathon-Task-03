from PIL import Image, ImageDraw
import os
import random
from datetime import datetime, timedelta

if not os.path.exists("receipts"):
    os.makedirs("receipts")

shops = ["Walmart", "Imtiaz", "Metro", "Carrefour", "AlFatah"]
base_date = datetime.today()

for i in range(1, 6):
    shop = random.choice(shops)
    total = round(random.uniform(5, 120), 2)
    date = (base_date - timedelta(days=random.randint(0, 60))).strftime("%Y-%m-%d")

    text = f"{shop}\nDate: {date}\nTotal Amount: {total}"


    img = Image.new("RGB", (500, 300), "white")
    draw = ImageDraw.Draw(img)
    draw.text((20, 50), text, fill="black")

    img.save(f"receipts/rec{i}.png")

print("5 fake receipt images created in receipts folder")
