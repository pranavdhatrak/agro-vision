from flask import Flask, jsonify, request, render_template
from database import get_connection
import torch
import torch.nn as nn
from torchvision import transforms, models
from PIL import Image
import requests
from urllib.parse import quote
from torchvision import datasets
from torch.utils.data import DataLoader
import torch.optim as optim
from torchvision import transforms
print("APP FILE LOADED")

app = Flask(__name__)
app.secret_key = "supersecretkey123"
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB limit

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

checkpoint = torch.load("plant_disease_model.pth", map_location=device)

model = models.mobilenet_v2(weights=None)
model.classifier[1] = nn.Linear(model.last_channel, len(checkpoint['classes']))
model.load_state_dict(checkpoint['model_state_dict'])
model = model.to(device)
model.eval()

class_names = checkpoint['classes']

transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(
        [0.485, 0.456, 0.406],
        [0.229, 0.224, 0.225]
    )
])

@app.route("/")
def home():
    return render_template("dashboard.html")

@app.route("/get-diseases")
def get_diseases():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM plant_diseases;")
    rows = cursor.fetchall()

    cursor.close()
    conn.close()

    return jsonify(rows)


@app.route("/upload")
def upload_page():
    return render_template("disease_detection.html")

@app.route("/predict", methods=["POST"])
def predict():
    try:
        if "file" not in request.files:
            return "No file uploaded"

        file = request.files["file"]

        image = Image.open(file).convert("RGB")
        image = transform(image).unsqueeze(0).to(device)

        with torch.no_grad():
            outputs = model(image)
            _, predicted = torch.max(outputs, 1)
            disease_name = class_names[predicted.item()]

        # Database fetch
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
        SELECT fertilizer, precautions, fertilizer_quantity,
               application_method, recommended_stage
        FROM plant_diseases
        WHERE LOWER(disease_name) = LOWER(%s);
        """, (disease_name,))

        result = cursor.fetchone()

        cursor.close()
        conn.close()

        if result:
            fertilizer, precautions, fertilizer_quantity, method, stage = result
        else:
            fertilizer = "Not available"
            precautions = "Not available"
            fertilizer_quantity = "Not available"
            method = "Not available"
            stage = "Not available"

        return render_template(
            "result.html",
            disease=disease_name,
            fertilizer=fertilizer,
            precautions=precautions,
            fertilizer_quantity=fertilizer_quantity,
            method=method,
            stage=stage
        )

    except Exception as e:
        return f"Error: {str(e)}"
@app.route("/crop-recommendation", methods=["GET", "POST"])
def crop_recommendation():
    if request.method == "POST":
        city = request.form["city"]

        api_key = "421da064093a5ec5589e082c7fbcfe71"
        url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"

        response = requests.get(url)
        data = response.json()
        print(data)

        if response.status_code != 200:
            return "City not found!"

        temperature = data["main"]["temp"]
        humidity = data["main"]["humidity"]

        # Simple rule-based logic
        if temperature > 30 and humidity > 60:
            crop = "Rice"
        elif temperature < 20:
            crop = "Wheat"
        elif 20 <= temperature <= 30:
            crop = "Maize"
        else:
            crop = "Millets"

        return render_template(
            "crop_result.html",
            city=city,
            temperature=temperature,
            humidity=humidity,
            crop=crop
        )
    return render_template("crop_form.html")
    
@app.route("/market-prices", methods=["GET", "POST"])
def market_prices():
    api_key = "579b464db66ec23bdd000001857ae44c155743435cb1b7282f8ae686"
    base_url = "https://api.data.gov.in/resource/35985678-0d79-46b4-9ed6-6f13308a1d24"

    url = f"{base_url}?api-key={api_key}&format=json&limit=10000"

    response = requests.get(url)
    data = response.json()
    records = data.get("records", [])

    selected_crop = None

    if request.method == "POST":
        selected_crop = request.form.get("crop")

        if selected_crop and selected_crop != "All":
            records = [
                r for r in records
                if selected_crop.lower() in r.get("Commodity", "").lower()
            ]

    print("Total records fetched:", len(records))

    return render_template("market_prices.html", records=records)


if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)