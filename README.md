# 🌱 AGRIBOT AI — Autonomous Smart Farming Rover & Plant Pathology System

**AGRIBOT AI** is an IoT and AI-powered 4WD agricultural rover designed for automated field patrolling, real-time micro-climate & soil monitoring, ultrasonic obstacle avoidance, and live leaf disease diagnostics using **OpenCV** and **Google Gemini Vision**.

---

## 🚀 Key Features

* **Hybrid Dual-Stack Control (Zero-Disconnect):**
  * **Classic Bluetooth (`AGRIBOT_BT`):** Instant, zero-lag manual rover driving via Android RC apps without Wi-Fi drops.
  * **Wi-Fi Telemetry & Autopilot (`STA` Mode):** Syncs live sensor data, obstacle radar, and autonomous patrol commands with the Python Flask backend and Streamlit dashboard.
* **AI Plant Leaf Health Scanner:**
  * Captures live plant leaf images via **ESP32-CAM (OV2640)** or manual upload.
  * Generates an **OpenCV HSV Chlorophyll vs. Necrotic Lesion Heatmap** alongside **Gemini Vision** pathology diagnostics (disease identification, severity score, symptoms, and treatment protocol).
* **Active Obstacle Shield & Safety Failsafe:**
  * **HC-SR04 Ultrasonic Sensor** triggers automatic braking and an active buzzer alert when an obstacle enters the `20 cm` safety zone.
  * **600ms Signal-Loss Failsafe** automatically halts all motors if control input stops.
* **Burnout-Safe Power Isolation Architecture:**
  * Uses a **3S BMS** and calibrated **LM2596 5.0V DC-DC Buck Converter** with strict isolation between the L298N `5V` regulator and ESP32 `VIN` to prevent back-EMF or voltage-spike burnout.
* **Animated Command Dashboard & CSV Export:**
  * Real-time Streamlit UI with live progress bars, animated sonar radar, voice/text commands, and one-click CSV farm health report export.

---

## 🛠️ Hardware Architecture & Pin Mapping

### 1. Main Controller (30-Pin ESP32 DevKit)

| Component | Module Pin | ESP32 GPIO | Function & Notes |
| :--- | :--- | :--- | :--- |
| **L298N Motor Driver** | `ENA` (Front Pin) | `GPIO 32` | Left Motors PWM Speed |
| **L298N Motor Driver** | `IN1` / `IN2` | `GPIO 26` / `GPIO 27` | Left Motors Direction |
| **L298N Motor Driver** | `IN3` / `IN4` | `GPIO 14` / `GPIO 16` | Right Motors Direction |
| **L298N Motor Driver** | `ENB` (Front Pin) | `GPIO 33` | Right Motors PWM Speed |
| **HC-SR04 Ultrasonic** | `TRIG` / `ECHO` | `GPIO 18` / `GPIO 19` | Front Obstacle Distance (`20 cm` threshold) |
| **HC-SR04 Ultrasonic** | `VCC` / `GND` | `3V3` / `GND` | Safe 3.3V logic operation |
| **Active Buzzer** | `+` / `-` | `GPIO 5` / `GND` | Obstacle & Pathogen Audio Alert |
| **DHT22 Sensor** | `DATA` | `GPIO 4` | Ambient Temperature & Humidity |
| **Soil Moisture Sensor** | `AO` | `GPIO 34` | Analog Soil Hydration (`0–100%`) |
| **Status Indicators** | Status / Power LED | `GPIO 17` / `GPIO 2` | System Ready & Power Feedback |

### 2. Power & Isolation Rules
* **12V Battery Pack (3S Li-ion + 3S BMS):** Powers L298N (`12V` & `GND`) and LM2596 Buck Converter (`IN+` & `IN-`).
* **LM2596 Buck Converter:** Calibrated strictly to **5.0V (`OUT+` / `OUT-`)** to power the ESP32 (`VIN`) and ESP32-CAM (`5V`).
* **Common Ground:** ESP32 `GND`, L298N `GND`, Buck Converter `OUT-`, and sensor `GND` lines are tied together. **Never connect L298N `5V` to ESP32 `VIN`.**

---

## 💻 Software Setup & Installation

### 1. Clone the Repository & Install Python Dependencies
```bash
git clone [https://github.com/](https://github.com/)<YOUR-USERNAME>/AGRIBOT-AI.git
cd AGRIBOT-AI

# Create and activate virtual environment (Windows PowerShell)
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Install required packages
pip install -r requirements.txt
```

### 2. Configure Environment Variables
Create a `.env` file in the root directory and add your Google Gemini API key:
```env
GEMINI_API_KEY=your_gemini_api_key_here
```

### 3. Flash ESP32 & ESP32-CAM Firmware
1. **Main Rover (`firmware/esp32_main/esp32_main.ino`):**
   * Open in Arduino IDE, select **Board:** `ESP32 Dev Module`.
   * Set **Partition Scheme:** `Huge APP (3MB No OTA/1MB SPIFFS)` (required for simultaneous Wi-Fi + Classic Bluetooth).
   * Update `STA_SSID` and `STA_PASSWORD` with your hotspot credentials and upload.
2. **Camera Module (`firmware/esp32_cam/esp32_cam_client.ino`):**
   * Select **Board:** `AI Thinker ESP32-CAM`.
   * Update `WIFI_SSID`, `WIFI_PASSWORD`, and `LAPTOP_IP` (`ipconfig` IPv4 address).
   * Connect `IO0` to `GND` during upload, then disconnect `IO0-GND` and press `RST`.

---

## ▶️ Running the System

1. **Start the Flask Backend (Terminal 1):**
   ```bash
   .\.venv\Scripts\Activate.ps1
   python backend/app.py
   ```
2. **Launch the Streamlit Dashboard (Terminal 2):**
   ```bash
   .\.venv\Scripts\Activate.ps1
   python -m streamlit run dashboard/streamlit_app.py
   ```
3. **Operate the Rover:**
   * **Manual Driving:** Pair your phone with **`AGRIBOT_BT`** via Bluetooth and use *Bluetooth RC Controller* for zero-disconnect driving.
   * **AI Monitoring & Leaf Scan:** Open `http://localhost:8501` to monitor live telemetry, toggle **Auto-Drive**, or click **Capture Leaf Photo** for instant OpenCV + Gemini Vision diagnostics.