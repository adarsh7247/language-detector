"""Train the Language Detector model and save honest test metrics.

Run from the backend folder, where language.csv should be kept:
    python train_model.py

The new model is saved as my_own_language_model_new.joblib so the
working model is never overwritten before the new one is tested.
"""

import json
import random
import sys
from pathlib import Path

import joblib
import pandas as pd
import sklearn
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.svm import LinearSVC

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "language.csv"
MODEL_FILE = BASE_DIR / "my_own_language_model_new.joblib"
METRICS_FILE = BASE_DIR / "model_metrics.json"

# The dataset label is misspelled; fix it so the model and the
# frontend both say "Portuguese".
LABEL_FIXES = {"Portugese": "Portuguese"}

# Rows in these languages should not contain Latin letters;
# if they do, the row is mislabeled or contaminated.
NON_LATIN_LANGUAGES = [
    "Arabic", "Hindi", "Korean", "Persian", "Pushto",
    "Russian", "Tamil", "Thai", "Urdu",
]


def load_dataset():
    if not DATA_FILE.exists():
        print(f"ERROR: '{DATA_FILE.name}' not found in the backend folder.")
        sys.exit(1)

    df = pd.read_csv(DATA_FILE)
    print(f"Original total rows: {len(df)}")

    # Drop missing values first, then convert to text.
    # (astype(str) first would turn missing values into the word "nan".)
    df = df.dropna(subset=["Text", "language"])
    df["Text"] = df["Text"].astype(str).str.strip()
    df["language"] = df["language"].astype(str).str.strip()
    df = df[df["Text"] != ""]

    # Duplicate texts in both train and test would inflate accuracy.
    before = len(df)
    df = df.drop_duplicates(subset=["Text"])
    print(f"Removed {before - len(df)} duplicate rows")

    bad_indices = df[
        df["language"].isin(NON_LATIN_LANGUAGES)
        & df["Text"].str.contains(r"[a-zA-Z]", regex=True)
    ].index
    print(f"Removed {len(bad_indices)} mislabeled rows")
    df = df.drop(bad_indices)

    df["language"] = df["language"].replace(LABEL_FIXES)
    print(f"Final dataset size: {len(df)}")
    print("\nRows per language:")
    print(df["language"].value_counts().to_string())
    return df


# The dataset sentences are formal, so everyday greetings are
# almost missing from it and short input fails. These common
# phrases are added to the training split only, repeated so the
# model actually learns them. Test rows are never touched.
COMMON_PHRASES = {
    "English": ["hello", "hi there", "good morning", "how are you",
                "thank you very much", "please help me", "i am fine today",
                "what is your name", "where are you going",
                "see you tomorrow", "welcome to my home",
                "this is a very good day", "i want to learn new things",
                "the people of this country speak many languages"],
    "Spanish": ["hola", "buenos dias", "como estas amigo", "muchas gracias",
                "por favor ayudame", "estoy bien hoy", "cual es tu nombre",
                "a donde vas", "hasta manana", "bienvenido a mi casa",
                "hoy es un buen dia", "quiero aprender cosas nuevas"],
    "Portuguese": ["ola", "bom dia", "como voce esta", "muito obrigado",
                   "por favor me ajude", "estou bem hoje",
                   "qual e o seu nome", "para onde voce vai", "ate amanha",
                   "bem vindo a minha casa", "hoje e um bom dia"],
    "Indonesian": ["halo", "selamat pagi", "apa kabar kamu",
                   "terima kasih banyak", "tolong bantu saya",
                   "saya baik hari ini", "siapa nama kamu",
                   "kamu mau ke mana", "sampai jumpa besok",
                   "selamat datang di rumah saya"],
    "French": ["bonjour", "merci beaucoup", "comment allez vous",
               "s il vous plait aidez moi", "je vais bien aujourd hui",
               "quel est votre nom", "ou allez vous", "a demain",
               "bienvenue chez moi", "aujourd hui est un beau jour"],
    "Dutch": ["hallo", "goedemorgen", "hoe gaat het met je",
              "hartelijk dank", "help mij alsjeblieft", "ik ben vandaag goed",
              "wat is je naam", "waar ga je heen", "tot morgen",
              "welkom bij mij thuis"],
    "Swedish": ["hej", "god morgon", "hur mar du", "tack sa mycket",
                "snalla hjalp mig", "jag mar bra idag", "vad heter du",
                "vart ska du", "vi ses imorgon", "valkommen hem till mig"],
    "Estonian": ["tere", "tere hommikust", "kuidas sul laheb",
                 "suur tanu", "palun aita mind", "mul laheb tana hasti",
                 "mis on sinu nimi", "kuhu sa lahed", "naeme homme",
                 "tere tulemast minu koju"],
    "Romanian": ["salut", "buna dimineata", "ce mai faci",
                 "multumesc foarte mult", "te rog ajuta ma",
                 "sunt bine astazi", "cum te numesti", "unde mergi",
                 "ne vedem maine", "bine ai venit la mine acasa"],
    "Turkish": ["merhaba", "gunaydin", "nasilsin arkadasim",
                "cok tesekkur ederim", "lutfen bana yardim et",
                "bugun iyiyim", "adin nedir", "nereye gidiyorsun",
                "yarin gorusuruz", "evime hos geldin"],
    "Latin": ["salve", "bonum mane", "quomodo vales", "gratias tibi ago",
              "quaeso me adiuva", "hodie bene valeo", "quod est nomen tuum",
              "quo vadis", "cras te videbo", "bene venisti ad domum meam"],
    "Hindi": ["नमस्ते", "सुप्रभात", "आप कैसे हैं", "बहुत धन्यवाद",
              "कृपया मेरी मदद कीजिए", "मैं आज ठीक हूँ", "आपका नाम क्या है",
              "आप कहाँ जा रहे हैं", "कल मिलते हैं", "मेरे घर में आपका स्वागत है"],
    "Urdu": ["السلام علیکم", "صبح بخیر", "آپ کیسے ہیں", "بہت شکریہ",
             "براہ کرم میری مدد کریں", "میں آج ٹھیک ہوں", "آپ کا نام کیا ہے",
             "آپ کہاں جا رہے ہیں", "کل ملتے ہیں", "میرے گھر میں خوش آمدید"],
    "Arabic": ["مرحبا", "صباح الخير", "كيف حالك اليوم", "شكرا جزيلا",
               "من فضلك ساعدني", "أنا بخير اليوم", "ما اسمك",
               "إلى أين تذهب", "أراك غدا", "مرحبا بك في بيتي"],
    "Persian": ["سلام", "صبح بخیر", "حالت چطور است", "خیلی ممنون",
                "لطفا به من کمک کن", "امروز خوب هستم", "اسم تو چیست",
                "کجا می روی", "فردا می بینمت", "به خانه من خوش آمدی"],
    "Pushto": ["سلام", "سهار مو ښه", "ته څنګه یې", "ډیره مننه",
               "مهرباني وکړئ له ما سره مرسته وکړئ", "زه نن ښه یم",
               "ستا نوم څه دی", "ته چیرته ځې", "سبا به سره وګورو"],
    "Russian": ["привет", "доброе утро", "как дела сегодня",
                "большое спасибо", "пожалуйста помоги мне",
                "у меня сегодня все хорошо", "как тебя зовут",
                "куда ты идешь", "увидимся завтра",
                "добро пожаловать в мой дом"],
    "Tamil": ["வணக்கம்", "காலை வணக்கம்", "நீங்கள் எப்படி இருக்கிறீர்கள்",
              "மிக்க நன்றி", "தயவுசெய்து எனக்கு உதவுங்கள்",
              "நான் இன்று நன்றாக இருக்கிறேன்", "உங்கள் பெயர் என்ன",
              "நீங்கள் எங்கே போகிறீர்கள்", "நாளை சந்திப்போம்"],
    "Thai": ["สวัสดี", "อรุณสวัสดิ์", "คุณสบายดีไหม", "ขอบคุณมาก",
             "กรุณาช่วยฉันหน่อย", "วันนี้ฉันสบายดี", "คุณชื่ออะไร",
             "คุณจะไปไหน", "เจอกันพรุ่งนี้", "ยินดีต้อนรับสู่บ้านของฉัน"],
    "Korean": ["안녕하세요", "좋은 아침입니다", "오늘 어떻게 지내세요",
               "대단히 감사합니다", "저를 도와주세요", "저는 오늘 잘 지냅니다",
               "이름이 무엇입니까", "어디에 가세요", "내일 만나요"],
    "Chinese": ["你好", "早上好", "你今天怎么样", "非常感谢你",
                "请帮助我一下", "我今天很好", "你叫什么名字",
                "你要去哪里", "明天见", "欢迎来到我家"],
    "Japanese": ["こんにちは", "おはようございます", "元気ですか",
                 "どうもありがとう", "助けてください", "今日は元気です",
                 "名前は何ですか", "どこへ行きますか", "また明日"],
}
COMMON_PHRASE_REPEATS = 15


def augment_training_data(texts, labels, seed=42):
    """Add short phrases from training rows so short input works better.

    This runs only on the training split, never on test rows,
    so the test accuracy stays honest. Single words can belong to
    more than one language, so short-text results still need testing.
    """
    rng = random.Random(seed)
    aug_texts = list(texts)
    aug_labels = list(labels)

    for text, label in zip(texts, labels):
        words = str(text).split()
        if len(words) < 2:
            continue

        phrases = set()
        max_size = min(3, len(words))
        attempts = 0
        while len(phrases) < 2 and attempts < 20:
            size = rng.randint(2, max_size)
            start = rng.randint(0, len(words) - size)
            phrases.add(" ".join(words[start:start + size]))
            attempts += 1
        for phrase in phrases:
            aug_texts.append(phrase)
            aug_labels.append(label)

        single_words = [w for w in words if len(w) >= 2]
        if single_words:
            aug_texts.append(rng.choice(single_words))
            aug_labels.append(label)

    for label, phrases in COMMON_PHRASES.items():
        for phrase in phrases:
            for _ in range(COMMON_PHRASE_REPEATS):
                aug_texts.append(phrase)
                aug_labels.append(label)

    return aug_texts, aug_labels


def build_pipeline():
    # Character patterns plus whole words: languages differ in
    # letter patterns, and common words are a strong extra signal.
    return Pipeline([
        ("features", FeatureUnion([
            ("char_vec", TfidfVectorizer(
                analyzer="char",
                ngram_range=(1, 5),
                max_features=200000,
                sublinear_tf=True,
            )),
            ("word_vec", TfidfVectorizer(
                analyzer="word",
                ngram_range=(1, 2),
                max_features=100000,
                sublinear_tf=True,
                token_pattern=r"(?u)\b\w+\b",
            )),
        ], transformer_weights={"word_vec": 1.5})),
        ("classifier", LinearSVC(
            class_weight="balanced", max_iter=3000, random_state=42
        )),
    ])


# One known sentence per language, with the expected answer,
# so the result is a pass/fail count and not just printed guesses.
SAMPLE_TESTS = {
    "English": "Language detection helps translation services and search engines understand written text.",
    "Hindi": "भाषा पहचान मॉडल आधुनिक सिस्टम में व्यापक रूप से उपयोग किए जाते हैं।",
    "Urdu": "زبان کی شناخت کرنے والے ماڈل جدید نظاموں میں وسیع پیمانے پر استعمال ہوتے ہیں۔",
    "Arabic": "تستخدم نماذج كشف اللغة على نطاق واسع في الأنظمة الحديثة لتحديد اللغة المكتوبة.",
    "Spanish": "Los modelos de detección de idioma se utilizan ampliamente en los sistemas modernos.",
    "French": "Les modèles de détection de la langue sont largement utilisés dans les systèmes modernes.",
    "Russian": "Модели определения языка широко используются в современных системах.",
    "Turkish": "Dil tespit modelleri modern sistemlerde yaygın olarak kullanılmaktadır.",
    "Swedish": "Språkidentifieringsmodeller används ofta i moderna system för att avgöra vilket språk som skrivs.",
    "Estonian": "Keeletuvastusmudelid kasutatakse kaasaegsetes süsteemides selleks, et kindlaks teha, mis keeles kirjutatakse.",
    "Tamil": "மொழி கண்டறிதல் மாதிரிகள் நவீன அமைப்புகளில் பரவலாக பயன்படுத்தப்படுகின்றன.",
    "Korean": "언어 감지 모델은 현대 시스템에서 널리 사용됩니다.",
    "Persian": "مدل‌های تشخیص زبان به طور گسترده‌ای در سیستم‌های مدرن استفاده می‌شوند.",
    "Pushto": "د ژبې د پېژندلو ماډلونه په عصري سیسټمونو کې پراخ کارول کېږي.",
    "Portuguese": "Os modelos de detecção de idioma são amplamente utilizados em sistemas modernos.",
    "Indonesian": "Model deteksi bahasa banyak digunakan dalam sistem modern untuk mengidentifikasi bahasa yang ditulis.",
    "Romanian": "Modelele de detectare a limbii sunt utilizate pe scară largă în sistemele moderne.",
    "Thai": "โมเดลตรวจจับภาษาถูกใช้งานอย่างกว้างขวางในระบบสมัยใหม่",
    "Dutch": "Taalherkenningsmodellen worden veel gebruikt in moderne systemen.",
    "Latin": "Modelli detectionis linguae in systematibus modernis late adhibentur.",
    "Chinese": "语言检测模型广泛应用于现代系统中，用于自动识别正在书写或口述的语言。",
    "Japanese": "言語検出モデルは、書かれた言語や話された言語を自動的に識別するために広く使用されています。",
}


def main():
    df = load_dataset()

    # Stratify keeps every language in the same proportion
    # in the train and test sets.
    x_train, x_test, y_train, y_test = train_test_split(
        df["Text"], df["language"],
        test_size=0.2, random_state=42, stratify=df["language"],
    )
    x_train, y_train = augment_training_data(x_train, y_train)
    print(f"\nTraining samples (after augmentation): {len(x_train)}")
    print(f"Testing samples: {len(x_test)}")

    pipeline = build_pipeline()
    print("\nTraining model...")
    pipeline.fit(x_train, y_train)
    print("Training complete.")

    y_pred = pipeline.predict(x_test)
    accuracy = accuracy_score(y_test, y_pred)
    print(f"\nModel Accuracy: {accuracy * 100:.2f}%\n")
    print(classification_report(y_test, y_pred, zero_division=0))

    print("--- Sample tests (expected -> detected) ---")
    passed = 0
    for expected, text in SAMPLE_TESTS.items():
        detected = str(pipeline.predict([text])[0])
        ok = detected == expected
        passed += ok
        print(f"{'PASS' if ok else 'FAIL'}  {expected} -> {detected}")
    print(f"Sample tests passed: {passed}/{len(SAMPLE_TESTS)}")

    # Save the metrics with the model, so any accuracy claim
    # later has a real source file behind it.
    report = classification_report(
        y_test, y_pred, output_dict=True, zero_division=0
    )
    metrics = {
        "accuracy": round(float(accuracy), 4),
        "macro_f1": round(float(report["macro avg"]["f1-score"]), 4),
        "train_samples": int(len(x_train)),
        "test_samples": int(len(x_test)),
        "languages": sorted(df["language"].unique().tolist()),
        "sample_tests_passed": f"{passed}/{len(SAMPLE_TESTS)}",
        "sklearn_version": sklearn.__version__,
    }
    METRICS_FILE.write_text(
        json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    joblib.dump(pipeline, MODEL_FILE)
    print(f"\nMetrics saved to: {METRICS_FILE.name}")
    print(f"New model saved to: {MODEL_FILE.name}")
    print("Test it first. Only then replace my_own_language_model.joblib.")


if __name__ == "__main__":
    main()
