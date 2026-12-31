<div align="center">

# 🌐 Language Detector

### Identify the language of any text across 22 languages — honestly, without fake confidence.

![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=flat-square&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-API-000000?style=flat-square&logo=flask&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-LinearSVC-F7931E?style=flat-square&logo=scikitlearn&logoColor=white)
![React](https://img.shields.io/badge/React-Vite-61DAFB?style=flat-square&logo=react&logoColor=black)
![Accuracy](https://img.shields.io/badge/Test_Accuracy-98.98%25-2E7D32?style=flat-square)
![Languages](https://img.shields.io/badge/Languages-22-1565C0?style=flat-square)

</div>

---

## Overview

Language Detector is a full-stack machine-learning application. A user
pastes text into the React frontend, the Flask backend identifies the
language, and the result is displayed instantly.

Unlike demos that show an invented confidence percentage, this app
reports an honest **Uncertain** state when the text is too short or
ambiguous to name one language responsibly.

## Key Features

- **22 supported languages** including Hindi, Urdu, Arabic, Chinese
  and Japanese
- **98.98% test accuracy** on 3,912 held-out samples
- **Hybrid detection** — unique-script rules plus an ML classifier
- **Honest uncertainty** for short, numeric, emoji-only or ambiguous
  input instead of a guessed answer
- **Clean React UI** with a supported-languages list and separate
  detected / uncertain states
- **Reproducible training** with saved metrics in
  `backend/model_metrics.json`

## Supported Languages

| | | | |
|---|---|---|---|
| Arabic | Chinese | Dutch | English |
| Estonian | French | Hindi | Indonesian |
| Japanese | Korean | Latin | Persian |
| Portuguese | Pushto | Romanian | Russian |
| Spanish | Swedish | Tamil | Thai |
| Turkish | Urdu | | |

## How It Works

```mermaid
flowchart LR
    A[User text] --> B[Clean text<br/>remove URLs]
    B --> C{Unique script?}
    C -->|Hangul, kana, Han,<br/>Devanagari, Tamil,<br/>Thai, Cyrillic| D[Direct answer]
    C -->|Latin or Arabic script| E[Char + Word TF-IDF<br/>FeatureUnion]
    E --> F[LinearSVC<br/>classifier]
    F --> G{Top-two margin<br/>large enough?}
    G -->|Yes| H[Detected language]
    G -->|No| I[Uncertain]
```

1. **Unique-script check** — Hangul can only be Korean, kana only
   Japanese, Han without kana/hangul Chinese, Devanagari Hindi,
   and similarly Tamil, Thai and Cyrillic (Russian).
2. **ML model** — shared scripts go to a scikit-learn pipeline:
   character TF-IDF (1–5 grams) combined with word TF-IDF (1–2 grams)
   through a `FeatureUnion`, classified by a balanced `LinearSVC`.
   Whole-word features carry extra weight because common words separate
   similar languages such as English, Latin and Indonesian.
3. **Uncertainty guard** — close top-two scores, letter-free input
   (numbers/emoji only) or a mostly unsupported script returns
   `uncertain: true` instead of a guess. This is why Urdu is never
   forced to Arabic: Arabic script is shared, so it always goes
   through the model.

## Model Results

| Item | Value |
|---|---|
| Original dataset | 22,000 rows |
| After cleaning | 19,556 rows (duplicates + mislabeled rows removed) |
| Split | Stratified 80/20 train/test |
| Training samples after augmentation | 62,813 |
| Test samples | 3,912 |
| **Test accuracy** | **98.98%** |
| Macro F1 | 0.99 |

Short-phrase and common-greeting augmentation is applied to the
**training split only**, so the test score remains honest.

Extra end-to-end terminal tests against the running API:

| Test set | Result |
|---|---|
| Small + big samples | 33/34 |
| Greetings (22 languages) | 20/22 |
| Everyday sentences (22 languages) | 22/22 |
| Tricky inputs (uppercase, typos, URL, numbers, emoji) | 9/9 |

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React, Vite |
| Backend | Python, Flask, Flask-CORS |
| Machine learning | scikit-learn, pandas, Joblib |
| Model | Char + Word TF-IDF `FeatureUnion` + `LinearSVC` |

## Run Locally

### Backend

From the `backend` folder:

```bash
python -m venv .venv
.venv\Scripts\activate.bat
pip install -r requirements.txt
python app.py
```

API runs at `http://127.0.0.1:5800`.

### Frontend

From `frontend/language-detector`:

```bash
npm install
npm run dev
```

Open the local URL printed by Vite, usually `http://localhost:5173`.

## API Reference

### `POST /detect`

Request:

```json
{ "text": "I am going to the market with my friends." }
```

Response:

```json
{ "language": "English", "uncertain": false }
```

Ambiguous or too-short text:

```json
{ "language": null, "uncertain": true }
```

Empty text returns HTTP `400` with an error message.

## Retrain the Model

Place the dataset at `backend/language.csv` with columns `Text` and
`language`, then run from the `backend` folder:

```bash
python train_model.py
```

The script cleans the data, trains the model, prints accuracy and a
classification report, saves metrics to `model_metrics.json`, and
writes the new model as `my_own_language_model_new.joblib` so the
working model is never overwritten before testing.

## Project Structure

```text
language-detector/
├── backend/
│   ├── app.py                        # Flask API + script/uncertainty guards
│   ├── train_model.py                # Training pipeline + saved metrics
│   ├── my_own_language_model.joblib  # Trained model
│   ├── model_metrics.json            # Verified test metrics
│   ├── test_samples.py               # Small + big sample API tests
│   └── test_more.py                  # Greetings / everyday / tricky tests
├── frontend/
│   └── language-detector/            # React + Vite app
└── README.md
```

## Known Limitations

- Roman-script Hindi/Urdu (Hinglish) is not reliably detected.
- Unsupported languages sharing the Latin script, such as German, can
  be mistaken for a similar supported language.
- Very short greetings in closely related languages can return
  Uncertain rather than a guessed answer.

## Author

**Adarsh Vishwakarma** — BTech, Artificial Intelligence and Data
Science, AKS University Satna.

GitHub: [@adarsh7247](https://github.com/adarsh7247)
