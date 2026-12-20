import json
import os
import time
import urllib.request


SYSTEM_PROMPT = """
Siz o'zbek tilidagi qisqa ijtimoiy video ssenariysi muallifisiz.
Sarlavha, 20-35 soniyali ovoz matni, yozuv (caption), 5 ta hashtag yarating.
Yangilik mavzusida noto'g'ri fakt bermang. Manba ko'rsatilmagan ma'lumotni taxmin deb belgilang.
Javob faqat JSON bo'lsin.
"""


def create_fallback(topic: str) -> dict:
    return {
        "title": topic[:70],
        "script": (
            f"Bu mavzu haqida qisqacha ma'lumot: {topic}. "
            "Eng so'nggi va ishonchli ma'lumotlarni rasmiy manbalardan tekshirish tavsiya qilinadi."
        ),
        "caption": f"{topic}\n\nBatafsil ma'lumot uchun izohlarda yozing.",
        "hashtags": ["yangiliklar", "texnologiya", "Uzbekistan"],
    }


def generate_content(topic: str) -> dict:
    api_key = os.getenv("OPENAI_API_KEY", "")
    if not api_key:
        return create_fallback(topic)

    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    payload = json.dumps({
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Mavzu: {topic}"},
        ],
        "response_format": {"type": "json_object"},
        "temperature": 0.7,
    }).encode()

    request = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        result = json.loads(response.read())

    content = json.loads(result["choices"][0]["message"]["content"])
    content.setdefault("title", topic[:70])
    content.setdefault("script", "")
    content.setdefault("caption", topic)
    content.setdefault("hashtags", ["yangiliklar"])
    return content


def generate_topic() -> str:
    api_key = os.getenv("OPENAI_API_KEY", "")
    if not api_key:
        themes = [
            "Dunyodagi eng qiziqarli sun'iy intellekt yangiliklari",
            "Bolalar uchun o'zbek multfilmlaridagi yangi texnologiyalar",
            "Texnologiya olamidagi eng muhim hafta yangiliklari",
        ]
        return themes[int(time.time()) % len(themes)]

    category = ("yangiliklar", "texnologiya", "multfilm")
    selected = category[int(time.time()) % len(category)]
    topic_request = (
        f"O'zbekcha 8-12 so'zli dolzarb mavzu bitta; mavzu turi: {selected}. "
        "Faqat mavzu yozing."
    )
    payload = json.dumps({
        "model": os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        "messages": [
            {"role": "system", "content": "Siz ijtimoiy video mavzularini tanlovchisiz."},
            {"role": "user", "content": topic_request},
        ],
        "temperature": 0.9,
    }).encode()
    request = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        result = json.loads(response.read())
    return result["choices"][0]["message"]["content"].strip()
