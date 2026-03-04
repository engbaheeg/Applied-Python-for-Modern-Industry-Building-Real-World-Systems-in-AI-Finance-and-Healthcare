
# =========================
# Section 9.1: Integrating IoT Data from Smartwatches and Monitors
# =========================
import paho.mqtt.client as mqtt
import json

# Define callback for when the client receives a connection response
def on_connect(client, userdata, flags, rc):
    print(f"Connected to MQTT Broker with result code {rc}")
    # Subscribe to our patient's specific telemetry topic
    client.subscribe("hospital/ward_1/patient_104/vitals")

# Define callback for when a PUBLISH message is received from the broker
def on_message(client, userdata, msg):
    payload = json.loads(msg.payload.decode('utf-8'))
    print(f"Live Vitals Received -> HR: {payload['heart_rate']} bpm | SpO2: {payload['spo2']}%")

# Initialize client and attach callbacks
client = mqtt.Client(client_id="HealthBackend_Node1")
client.on_connect = on_connect
client.on_message = on_message

# Connect to a public test broker (in production, use a secure, private broker)
client.connect("test.mosquitto.org", 1883, 60)

# Start the network loop (commented out to prevent blocking in this script)
# client.loop_forever()


# =========================
# Section 9.2: Processing Continuous Heart Rate and Oxygen Streams
# =========================
from collections import deque
import statistics

class VitalsProcessor:
    def __init__(self, window_size=5):
        # Create a double-ended queue to hold the last 'N' readings
        self.hr_window = deque(maxlen=window_size)
        
    def process_new_reading(self, raw_heart_rate):
        # Filter out obvious hardware errors (e.g., watch removed from wrist)
        if raw_heart_rate < 30 or raw_heart_rate > 250:
            print("Sensor error detected. Dropping reading.")
            return None
            
        self.hr_window.append(raw_heart_rate)
        
        # Only calculate an average if our window is full
        if len(self.hr_window) == self.hr_window.maxlen:
            smoothed_hr = statistics.mean(self.hr_window)
            return round(smoothed_hr, 1)
        
        return None

processor = VitalsProcessor(window_size=3)
# Simulating incoming data: Notice the anomalous '0' caused by a sensor glitch
stream = [72, 74, 0, 75, 76, 75]

for reading in stream:
    smoothed = processor.process_new_reading(reading)
    if smoothed:
        print(f"Validated moving average: {smoothed} bpm")

# =========================
# Section 9.3: Triggering Emergency Alerts with Anomaly Detection
# =========================
import numpy as np

class AnomalyDetector:
    def __init__(self, baseline_history):
        self.history = baseline_history
        self.threshold = 3.0 # Alert if reading is 3 standard deviations away

    def evaluate_vitals(self, current_hr):
        mean_hr = np.mean(self.history)
        std_dev = np.std(self.history)
        
        # Prevent division by zero if all history values are identical
        if std_dev == 0:
            return False
            
        z_score = abs((current_hr - mean_hr) / std_dev)
        
        if z_score > self.threshold:
            print(f"EMERGENCY ALERT! Z-Score: {z_score:.2f} | Current HR: {current_hr}")
            return True
        return False

# Patient's resting heart rate over the last 10 minutes
patient_history = [60, 62, 61, 59, 60, 63, 61, 60]
detector = AnomalyDetector(patient_history)

# A sudden, dangerous spike occurs
detector.evaluate_vitals(145)


# =========================
# Section 9.4: Ensuring Zero-Downtime Deployments for Critical Care Apps
# =========================
from fastapi import FastAPI, Response, status
import psutil

app = FastAPI()

@app.get("/healthz")
def health_check(response: Response):
    # Check if CPU usage is dangerously high
    cpu_usage = psutil.cpu_percent(interval=0.1)
    
    # Simulate checking a connection to the MQTT broker or Database
    database_connected = True 
    
    if cpu_usage > 95.0 or not database_connected:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return {"status": "unhealthy", "cpu": cpu_usage, "db_up": database_connected}
        
    return {"status": "healthy", "cpu": cpu_usage, "db_up": database_connected}
