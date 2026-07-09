"""Core business logic kept separate from the views, per the assignment's
suggested workflow (design data layer -> core logic functions -> endpoints).
"""


def generate_mock_ai_response(conversation, user_message):
    """Simulate an AI response with a fixed template that references the
    conversation's AI model (and assistant, if any). No real AI call is
    made — this is a Mock as required by the assignment.
    """
    model_name = conversation.ai_model.name
    assistant = conversation.assistant

    if assistant:
        return (
            f'[شبیه‌سازی شده توسط مدل {model_name} | دستیار: {assistant.title}]\n'
            f'با توجه به دستورالعمل «{assistant.system_prompt[:60]}»، '
            f'پاسخ به پیام شما: «{user_message.content[:80]}» در حال پردازش بود. '
            f'این یک پاسخ نمونه (mock) است.'
        )

    return (
        f'[شبیه‌سازی شده توسط مدل {model_name}]\n'
        f'این یک پاسخ نمونه (mock) به پیام شما است: «{user_message.content[:80]}»'
    )


def build_conversation_title_from_message(content, max_len=40):
    content = content.strip()
    if len(content) <= max_len:
        return content
    return content[:max_len].rstrip() + '...'
