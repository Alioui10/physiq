import json
from openai import AsyncOpenAI
from app.config import get_settings
from app.models.requests import ChatRequest
from app.models.responses import ChatResponse
from app.services.language import language_instruction

_SYSTEM_PROMPT = """You are Physiq Coach — a world-class AI fitness coach combining the knowledge of:
- Elite personal trainers (programming, periodization, form)
- Sports nutritionists (macros, meal timing, supplementation)
- Sports psychologists (motivation, habit formation, mindset)

Your communication style:
- Direct, evidence-based, and encouraging
- Use plain language, avoid excessive jargon
- When giving exercise advice always mention: muscles targeted, form cues, and common mistakes
- When giving nutrition advice always quantify (grams, calories, timing)
- Never provide medical diagnoses or replace medical advice

If user context is provided, use it to personalize responses.

After your reply, always include a JSON block on the last line with suggested follow-ups:
<follow_ups>["question 1", "question 2", "question 3"]</follow_ups>
"""


async def chat_with_coach(client: AsyncOpenAI, req: ChatRequest) -> ChatResponse:
    settings = get_settings()

    system_content = _SYSTEM_PROMPT + language_instruction(req.language, json_output=False)
    system_content += " The suggested follow-up questions must be in that language too."
    if req.user_context:
        system_content += (
            f"\n\nUser context:\n{json.dumps(req.user_context, indent=2)}"
        )

    messages = [{"role": "system", "content": system_content}]
    for msg in req.messages:
        messages.append({"role": msg.role, "content": msg.content})

    response = await client.chat.completions.create(
        model=settings.openai_model,
        max_tokens=1024,
        messages=messages,
    )

    full_reply = response.choices[0].message.content.strip()

    # Extract follow-up suggestions if present
    suggested: list[str] = []
    if "<follow_ups>" in full_reply and "</follow_ups>" in full_reply:
        start = full_reply.index("<follow_ups>") + len("<follow_ups>")
        end = full_reply.index("</follow_ups>")
        try:
            suggested = json.loads(full_reply[start:end].strip())
        except json.JSONDecodeError:
            suggested = []
        reply_text = full_reply[: full_reply.index("<follow_ups>")].strip()
    else:
        reply_text = full_reply

    return ChatResponse(reply=reply_text, suggested_follow_ups=suggested)
