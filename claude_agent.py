"""
Groq API yordamida "agent" mantiqi (BEPUL, tez ishlaydi).
Foydalanuvchi xabarini Llama modeliga yuboramiz, model kerakli tool'ni tanlaydi
(vazifa qo'shish, ro'yxatni ko'rsatish, eslatma qo'yish va h.k.),
biz shu tool'ni bajarib natijani qaytaramiz, model esa foydalanuvchiga
tabiiy tilda javob yozadi.

Groq bepul API key beradi: https://console.groq.com/keys
"""
import os
import json
from groq import Groq
import httpx
import dateparser  # tabiiy til orqali sana/vaqtni aniqlash uchun

import database as db

# http_client'ni aniq belgilab beramiz — bu ba'zi serverlarda (Railway kabi)
# avtomatik proxy sozlamalari tufayli yuzaga keladigan
# "unexpected keyword argument 'proxies'" xatosining oldini oladi.
client = Groq(
    api_key=os.environ["GROQ_API_KEY"],
    http_client=httpx.Client(),
)
MODEL = "openai/gpt-oss-120b"  # Groq'dagi bepul, kuchli model (Llama modellari bekor qilingan)

SYSTEM_PROMPT = """Sen foydalanuvchining shaxsiy yordamchisisan (Telegram bot ichida ishlaysan).
Vazifang: foydalanuvchiga vazifalarni (tasks) va eslatmalarni (reminders) boshqarishda yordam berish.

Qoidalar:
- Har doim o'zbek tilida, qisqa va do'stona javob ber.
- Foydalanuvchi vazifa haqida gapirsa (masalan "non olib kelish kerak"), add_task tool'ini chaqir.
- Foydalanuvchi "ro'yxatimni ko'rsat", "vazifalarim nima" desa, list_tasks tool'ini chaqir.
- Foydalanuvchi biror narsani vaqt bilan aytsa ("ertaga soat 15:00 da qo'ng'iroq qilish"), set_reminder tool'ini chaqir va vaqtni tabiiy tildagi ko'rinishda uzat (masalan "ertaga soat 15:00").
- Vazifa bajarilgan deyilsa (masalan "1-vazifani bajardim"), complete_task tool'ini chaqir.
- O'chirish so'ralsa, delete_task tool'ini chaqir.
- Agar foydalanuvchi shunchaki suhbatlashmoqchi bo'lsa (tool kerak bo'lmasa), oddiy javob ber.
"""

# Groq OpenAI-uslubidagi "function calling" formatidan foydalanadi
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "add_task",
            "description": "Foydalanuvchi uchun yangi vazifa (to-do) qo'shadi.",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "Vazifa matni"}
                },
                "required": ["title"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_tasks",
            "description": "Foydalanuvchining bajarilmagan vazifalari ro'yxatini qaytaradi.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "complete_task",
            "description": "Berilgan ID'li vazifani bajarilgan deb belgilaydi.",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_id": {"type": "integer", "description": "Vazifa ID raqami"}
                },
                "required": ["task_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "delete_task",
            "description": "Berilgan ID'li vazifani o'chiradi.",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_id": {"type": "integer", "description": "Vazifa ID raqami"}
                },
                "required": ["task_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "set_reminder",
            "description": "Foydalanuvchi uchun berilgan vaqtda eslatma o'rnatadi.",
            "parameters": {
                "type": "object",
                "properties": {
                    "text": {"type": "string", "description": "Eslatma matni"},
                    "when": {
                        "type": "string",
                        "description": "Vaqt tabiiy tilda, masalan 'ertaga soat 15:00' yoki '2 soatdan keyin'",
                    },
                },
                "required": ["text", "when"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_reminders",
            "description": "Foydalanuvchining hali yuborilmagan eslatmalarini qaytaradi.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
]


def _execute_tool(tool_name: str, tool_input: dict, user_id: int, chat_id: int) -> str:
    """Tool'ni bajaradi va natijani matn/JSON ko'rinishida qaytaradi."""
    if tool_name == "add_task":
        task_id = db.add_task(user_id, tool_input["title"])
        return json.dumps({"status": "ok", "task_id": task_id})

    if tool_name == "list_tasks":
        tasks = db.list_tasks(user_id)
        return json.dumps({"tasks": tasks})

    if tool_name == "complete_task":
        ok = db.complete_task(user_id, tool_input["task_id"])
        return json.dumps({"status": "ok" if ok else "not_found"})

    if tool_name == "delete_task":
        ok = db.delete_task(user_id, tool_input["task_id"])
        return json.dumps({"status": "ok" if ok else "not_found"})

    if tool_name == "set_reminder":
        parsed_time = dateparser.parse(
            tool_input["when"],
            languages=["uz", "ru"],
            settings={"PREFER_DATES_FROM": "future"},
        )
        if not parsed_time:
            return json.dumps({"status": "error", "message": "Vaqtni tushunolmadim"})
        db.add_reminder(user_id, chat_id, tool_input["text"], parsed_time.isoformat())
        return json.dumps({"status": "ok", "remind_at": parsed_time.isoformat()})

    if tool_name == "list_reminders":
        reminders = db.list_reminders(user_id)
        return json.dumps({"reminders": reminders})

    return json.dumps({"status": "error", "message": "Noma'lum tool"})


def handle_message(user_id: int, chat_id: int, user_text: str) -> str:
    """Foydalanuvchi xabarini Groq'ga yuboradi, tool chaqiruvlarini bajaradi,
    va yakuniy matnli javobni qaytaradi."""
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_text},
    ]

    # Cheksiz loop'ni oldini olish uchun maksimal urinishlar soni
    for _ in range(5):
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
            max_tokens=1024,
        )
        msg = response.choices[0].message

        if not msg.tool_calls:
            # Oddiy matnli javob — tugatamiz
            return msg.content or "..."

        # Assistant xabarini tarixga qo'shamiz (tool_calls bilan birga)
        messages.append(
            {
                "role": "assistant",
                "content": msg.content or "",
                "tool_calls": [
                    {
                        "id": tc.id,
                        "type": "function",
                        "function": {
                            "name": tc.function.name,
                            "arguments": tc.function.arguments,
                        },
                    }
                    for tc in msg.tool_calls
                ],
            }
        )

        # Har bir tool chaqiruvini bajarib, natijani tarixga qo'shamiz
        for tc in msg.tool_calls:
            tool_input = json.loads(tc.function.arguments)
            result = _execute_tool(tc.function.name, tool_input, user_id, chat_id)
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": result,
                }
            )

    return "Kechirasiz, so'rovni bajarolmadim. Iltimos, boshqacha ifodalab ko'ring."
