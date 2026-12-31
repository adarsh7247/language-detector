from pathlib import Path
import re

import joblib
from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# Load the model from the same folder as this file,
# so the backend works no matter which folder it is started from.
MODEL_PATH = Path(__file__).resolve().parent / "my_own_language_model.joblib"
model = joblib.load(MODEL_PATH)

URL_PATTERN = re.compile(r"https?://\S+|www\.\S+")

# If the top two model scores are closer than this, the text is
# too short or too mixed to name one language honestly.
UNCERTAIN_MARGIN = 0.15


def clean_text(text):
    """Remove links and extra spaces before sending text to the model."""
    text = URL_PATTERN.sub(" ", text)
    return re.sub(r"\s+", " ", text).strip()


# Some scripts are used by only one supported language, so the
# script itself is a certain answer. Shared scripts are NOT here:
# Arabic script is shared by Urdu/Arabic/Persian/Pushto and Latin
# script by many languages, so those still go to the ML model.
UNIQUE_SCRIPTS = [
    ("Korean", r"[\uac00-\ud7a3]"),      # Hangul syllables
    ("Japanese", r"[\u3040-\u30ff]"),    # Hiragana / Katakana
    ("Chinese", r"[\u4e00-\u9fff]"),     # Han characters, no kana/hangul
    ("Hindi", r"[\u0900-\u097f]"),       # Devanagari
    ("Tamil", r"[\u0b80-\u0bff]"),       # Tamil
    ("Thai", r"[\u0e00-\u0e7f]"),        # Thai
    ("Russian", r"[\u0400-\u04ff]"),     # Cyrillic
]


def detect_unique_script(text):
    """Return a language only when a unique script dominates the text."""
    letters = [char for char in text if char.isalpha()]
    if len(letters) < 2:
        return None

    for language, pattern in UNIQUE_SCRIPTS:
        count = len(re.findall(pattern, text))
        if count >= 2 and count / len(letters) >= 0.6:
            return language
    return None


# Letters from scripts the 22 supported languages actually use.
# Text mostly in another script (for example Bengali or Greek)
# cannot be one of the supported languages.
SUPPORTED_SCRIPT_PATTERN = re.compile(
    r"[A-Za-z\u00c0-\u024f"          # Latin script languages
    r"\u0400-\u04ff"                 # Russian
    r"\u0600-\u06ff"                 # Urdu / Arabic / Persian / Pushto
    r"\u0900-\u097f"                 # Hindi
    r"\u0b80-\u0bff"                 # Tamil
    r"\u0e00-\u0e7f"                 # Thai
    r"\u3040-\u30ff\u4e00-\u9fff"    # Japanese / Chinese
    r"\uac00-\ud7a3]"                # Korean
)


def detect_language(text):
    """Return the detected language, or mark the result uncertain."""
    cleaned = clean_text(text)
    if not cleaned:
        return {"language": None, "uncertain": True}

    letters = [char for char in cleaned if char.isalpha()]
    if not letters:
        # Only numbers, emoji or symbols: there is no language here.
        # Without this check the model guesses from an empty input.
        return {"language": None, "uncertain": True}

    supported = len(SUPPORTED_SCRIPT_PATTERN.findall(cleaned))
    if supported / len(letters) < 0.5:
        return {"language": None, "uncertain": True}

    script_language = detect_unique_script(cleaned)
    if script_language:
        return {"language": script_language, "uncertain": False}

    scores = model.decision_function([cleaned])[0]
    top_two = sorted(scores, reverse=True)[:2]
    if top_two[0] - top_two[1] < UNCERTAIN_MARGIN:
        return {"language": None, "uncertain": True}

    return {
        "language": str(model.classes_[scores.argmax()]),
        "uncertain": False,
    }


@app.route("/detect", methods=["POST"])
def detect():
    data = request.get_json(silent=True) or {}
    text = data.get("text", "")

    if not isinstance(text, str) or not text.strip():
        return jsonify({"error": "No text provided"}), 400

    return jsonify(detect_language(text))


@app.route("/", methods=["GET"])
def home():
    return "Language Detection API Running ✅"


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5800, debug=False)
