import os

# Apni Google AI Studio API key yahan daalo (https://aistudio.google.com)
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# Server & Dashboard Settings
BACKEND_HOST = "0.0.0.0"
BACKEND_PORT = 5000
BACKEND_URL = "http://127.0.0.1:5000"

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "backend", "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Safety & AI Thresholds (As per Synopsis Section 5.7 & 5.8)
CONFIDENCE_THRESHOLD = 60          # Isse kam confidence par "Uncertain Prediction" dikhayega
COMMAND_TIMEOUT_SECONDS = 5        # Wi-Fi timeout safety threshold