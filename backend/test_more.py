"""Extra terminal tests for the running Language Detector backend.

Backend first, in another terminal:
    python app.py

Then from the backend folder:
    python test_more.py

Groups: greetings for all 22 languages, everyday medium
sentences, tricky inputs, and info-only cases that are not
counted (Roman Hindi, unsupported languages, mixed text).
"""

import json
import sys
import urllib.error
import urllib.request

API_URL = "http://127.0.0.1:5800/detect"

GREETINGS = [
    ("English", "good evening my friend"),
    ("Spanish", "buenas tardes amigo"),
    ("Portuguese", "boa tarde meu amigo"),
    ("Indonesian", "selamat sore teman"),
    ("French", "bonsoir mon ami"),
    ("Dutch", "goedenavond mijn vriend"),
    ("Swedish", "god kvall min van"),
    ("Estonian", "tere ohtust mu sober"),
    ("Romanian", "buna seara prietenul meu"),
    ("Turkish", "iyi aksamlar arkadasim"),
    ("Latin", "bonum vesperum amice"),
    ("Hindi", "शुभ संध्या मेरे दोस्त"),
    ("Urdu", "شام بخیر میرے دوست"),
    ("Arabic", "مساء الخير يا صديقي"),
    ("Persian", "عصر بخیر دوست من"),
    ("Pushto", "ماښام مو ښه زما ملګریه"),
    ("Russian", "добрый вечер мой друг"),
    ("Tamil", "மாலை வணக்கம் என் நண்பா"),
    ("Thai", "สวัสดีตอนเย็นเพื่อนของฉัน"),
    ("Korean", "좋은 저녁입니다 친구"),
    ("Chinese", "晚上好我的朋友"),
    ("Japanese", "こんばんは友達"),
]

EVERYDAY = [
    ("English", "I am going to the market with my friends in the morning."),
    ("Spanish", "Hoy voy al mercado con mis amigos por la mañana."),
    ("Portuguese", "Hoje vou ao mercado com os meus amigos de manhã."),
    ("Indonesian", "Hari ini saya pergi ke pasar bersama teman-teman saya."),
    ("French", "Aujourd'hui je vais au marché avec mes amis le matin."),
    ("Dutch", "Vandaag ga ik met mijn vrienden naar de markt."),
    ("Swedish", "Idag går jag till marknaden med mina vänner på morgonen."),
    ("Estonian", "Täna lähen ma koos sõpradega turule hommikul."),
    ("Romanian", "Astăzi merg la piață cu prietenii mei dimineața."),
    ("Turkish", "Bugün sabah arkadaşlarımla pazara gidiyorum."),
    ("Latin", "Hodie mane cum amicis meis ad forum eo."),
    ("Hindi", "मैं आज सुबह अपने दोस्तों के साथ बाजार जा रहा हूँ।"),
    ("Urdu", "میں آج صبح اپنے دوستوں کے ساتھ بازار جا رہا ہوں۔"),
    ("Arabic", "أذهب اليوم إلى السوق مع أصدقائي في الصباح."),
    ("Persian", "من امروز صبح با دوستانم به بازار می روم."),
    ("Pushto", "زه نن سهار له خپلو ملګرو سره بازار ته ځم."),
    ("Russian", "Сегодня утром я иду на рынок с моими друзьями."),
    ("Tamil", "நான் இன்று காலையில் என் நண்பர்களுடன் சந்தைக்கு செல்கிறேன்."),
    ("Thai", "วันนี้ฉันไปตลาดกับเพื่อนๆ ในตอนเช้า"),
    ("Korean", "오늘 아침에 친구들과 함께 시장에 갑니다."),
    ("Chinese", "我今天早上和朋友一起去市场。"),
    ("Japanese", "今日の朝、友達と一緒に市場へ行きます。"),
]

TRICKY = [
    ("English", "HELLO HOW ARE YOU TODAY"),
    ("English", "I am goign to the markte tomorow with my freinds"),
    ("Spanish", "¿Cómo estás? ¡Muy bien, gracias!"),
    ("English", "Please check this link https://example.com and tell me the answer"),
    (None, "12345 67890"),
    (None, "😀😀😀"),
    ("Hindi", "मेरा नाम आदर्श है"),
    ("Chinese", "谢谢"),
    ("Japanese", "ありがとう"),
]

INFO_ONLY = [
    "mera naam adarsh hai aur main satna se hoon",
    "aap kaise hain main theek hoon",
    "Guten Morgen wie geht es dir heute",
    "আমি আজ বাজারে যাচ্ছি আমার বন্ধুদের সাথে",
    "hello doston aaj hum market jayenge",
]


def detect(text):
    body = json.dumps({"text": text}).encode("utf-8")
    request = urllib.request.Request(
        API_URL,
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        return {"http_error": error.code}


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
        results = [
            run_group("Greetings", GREETINGS),
            run_group("Everyday sentences", EVERYDAY),
            run_group("Tricky inputs", TRICKY),
        ]
    except (urllib.error.URLError, ConnectionError, TimeoutError) as error:
        print(f"\nBackend se jawab nahi mila: {error}")
        print("Pehle dusre terminal me backend chalao: python app.py")
        sys.exit(1)

    print("\n--- Info only (not counted) ---")
    for text in INFO_ONLY:
        answer = detect(text)
        detected = None if answer.get("uncertain") else answer.get("language")
        print(f"INFO  detected={detected or 'Uncertain'}  text={text[:45]}")

    total_passed = sum(passed for passed, _ in results)
    total = sum(count for _, count in results)
    print(f"\nTOTAL: {total_passed}/{total} passed")


if __name__ == "__main__":
    main()
