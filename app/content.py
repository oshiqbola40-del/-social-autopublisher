import json
import os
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
