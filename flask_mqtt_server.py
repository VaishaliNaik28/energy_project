from flask import Flask, jsonify
import paho.mqtt.client as mqtt
import json
import csv
import os
import joblib

app = Flask(__name__)
latest_data = {}

# Load trained ML model
model = joblib.load("energy_model.pkl")
print("ML model loaded successfully")

def normalize_data(data):
    return {
        "voltage": data["voltage"] / 250,
        "current": data["current"] / 10,
        "power": data["power"] / 5000,
        "energy": data["energy"],
        "pf": data["power_factor"]
    }

def save_data(data):
    file_exists = os.path.isfile("energy_data.csv")
    with open("energy_data.csv", "a", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["voltage", "current", "power", "energy", "pf", "pf_predicted"]
        )
        if not file_exists:
            writer.writeheader()
        writer.writerow(data)

def on_message(client, userdata, msg):
    global latest_data
    raw_data = json.loads(msg.payload.decode())

    normalized = normalize_data(raw_data)

    features = [[
        normalized["voltage"],
        normalized["current"],
        normalized["power"],
        normalized["energy"]
    ]]
    predicted_pf = model.predict(features)[0]
    normalized["pf_predicted"] = round(predicted_pf, 3)
    #normalized["pf_predicted"] = 0

    latest_data = normalized
    save_data(latest_data)
    print("Received & Saved:", latest_data)

# MQTT setup
client = mqtt.Client()
client.on_message = on_message
client.connect("localhost", 1883)
client.subscribe("smartbuilding/energy/pzem01")
client.loop_start()

@app.route("/data")
def get_data():
    return jsonify(latest_data)

if __name__ == "__main__":
    app.run(port=5000)
