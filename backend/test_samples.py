"""Test the running Language Detector backend from the terminal.

First start the backend in another terminal:
    python app.py

Then run this file from the backend folder:
    python test_samples.py

It sends small samples, big samples and edge cases to
http://127.0.0.1:5800/detect and prints PASS or FAIL for each.
Expected value None means the answer should be "Uncertain".
"""

import json
import sys
import urllib.error
import urllib.request

API_URL = "http://127.0.0.1:5800/detect"

SMALL_SAMPLES = [
    ("English", "hello how are you today"),
    ("Spanish", "hola amigo como estas"),
    ("French", "bonjour merci beaucoup"),
    ("Hindi", "नमस्ते आप कैसे हैं"),
    ("Urdu", "یہ کتاب بہت اچھی ہے"),
    ("Arabic", "هذا كتاب جميل جدا"),
    ("Chinese", "你好你今天怎么样"),
    ("Japanese", "こんにちは元気ですか"),
    ("Korean", "안녕하세요 오늘 어때요"),
    ("Russian", "привет как дела сегодня"),
    (None, "https://example.com/some/page"),
    (None, "ok"),
]

BIG_SAMPLES = [
    ("English", "Language detection helps translation services and search engines understand written text."),
    ("Hindi", "भाषा पहचान मॉडल आधुनिक सिस्टम में व्यापक रूप से उपयोग किए जाते हैं।"),
    ("Urdu", "زبان کی شناخت کرنے والے ماڈل جدید نظاموں میں وسیع پیمانے پر استعمال ہوتے ہیں۔"),
    ("Arabic", "تستخدم نماذج كشف اللغة على نطاق واسع في الأنظمة الحديثة لتحديد اللغة المكتوبة."),
    ("Spanish", "Los modelos de detección de idioma se utilizan ampliamente en los sistemas modernos."),
    ("French", "Les modèles de détection de la langue sont largement utilisés dans les systèmes modernes."),
    ("Russian", "Модели определения языка широко используются в современных системах."),
    ("Turkish", "Dil tespit modelleri modern sistemlerde yaygın olarak kullanılmaktadır."),
    ("Swedish", "Språkidentifieringsmodeller används ofta i moderna system för att avgöra vilket språk som skrivs."),
    ("Estonian", "Keeletuvastusmudelid kasutatakse kaasaegsetes süsteemides selleks, et kindlaks teha, mis keeles kirjutatakse."),
    ("Tamil", "மொழி கண்டறிதல் மாதிரிகள் நவீன அமைப்புகளில் பரவலாக பயன்படுத்தப்படுகின்றன."),
    ("Korean", "언어 감지 모델은 현대 시스템에서 널리 사용됩니다."),
    ("Persian", "مدل‌های تشخیص زبان به طور گسترده‌ای در سیستم‌های مدرن استفاده می‌شوند."),
    ("Pushto", "د ژبې د پېژندلو ماډلونه په عصري سیسټمونو کې پراخ کارول کېږي."),
    ("Portuguese", "Os modelos de detecção de idioma são amplamente utilizados em sistemas modernos."),
    ("Indonesian", "Model deteksi bahasa banyak digunakan dalam sistem modern untuk mengidentifikasi bahasa yang ditulis."),
    ("Romanian", "Modelele de detectare a limbii sunt utilizate pe scară largă în sistemele moderne."),
    ("Thai", "โมเดลตรวจจับภาษาถูกใช้งานอย่างกว้างขวางในระบบสมัยใหม่"),
    ("Dutch", "Taalherkenningsmodellen worden veel gebruikt in moderne systemen."),
    ("Latin", "Modelli detectionis linguae in systematibus modernis late adhibentur."),
    ("Chinese", "语言检测模型广泛应用于现代系统中，用于自动识别正在书写或口述的语言。"),
    ("Japanese", "言語検出モデルは、書かれた言語や話された言語を自動的に識別するために広く使用されています。"),
]


def detect(text):
    """Send one text to the backend and return its JSON answer."""
    body = json.dumps({"text": text}).encode("utf-8")
    request = urllib.request.Request(
        API_URL,
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=10) as response:
        return json.loads(response.read().decode("utf-8"))


def run_group(title, samples):
    print(f"\n--- {title} ---")
    passed = 0
    for expected, text in samples:
        answer = detect(text)
        detected = None if answer.get("uncertain") else answer.get("language")
        ok = detected == expected
        passed += ok
        print(
            f"{'PASS' if ok else 'FAIL'}  "
            f"expected={expected or 'Uncertain'}  "
            f"detected={detected or 'Uncertain'}  "
            f"text={text[:45]}"
        )
    print(f"{title}: {passed}/{len(samples)} passed")
    return passed, len(samples)


def main():
    try:
        small_passed, small_total = run_group("Small samples", SMALL_SAMPLES)
        big_passed, big_total = run_group("Big samples", BIG_SAMPLES)
    except (urllib.error.URLError, ConnectionError, TimeoutError) as error:
        print(f"\nBackend se jawab nahi mila: {error}")
        print("Pehle dusre terminal me backend chalao: python app.py")
        sys.exit(1)

    total_passed = small_passed + big_passed
    total = small_total + big_total
    print(f"\nTOTAL: {total_passed}/{total} passed")


if __name__ == "__main__":
    main()
