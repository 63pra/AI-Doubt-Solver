import base64
import json
import os

import anthropic
from dotenv import load_dotenv

load_dotenv()

MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-5-5")


def ask_claude(prompt, image=None, max_tokens=1500):
    content = [{"type": "text", "text": prompt}]
    if image:
        # image is the uploaded file from streamlit
        content.insert(0, {"type": "image", "source": {"type": "base64", "media_type": image.type,
                                                      "data": base64.b64encode(image.getvalue()).decode()}})
    if not os.getenv("ANTHROPIC_API_KEY"):
        raise ValueError("ANTHROPIC_API_KEY is missing. Add it in the .env file")
    client = anthropic.Anthropic()
    response = client.messages.create(model=MODEL, max_tokens=max_tokens,
                                      messages=[{"role": "user", "content": content}])
    return response.content[0].text


def solve_doubt(question, subject, level, image=None):
    prompt = f"""You are a helpful teacher. A {level} student has a doubt in {subject}.
Explain the answer step by step in simple language. Number the steps.
At the end write the final answer and one line about the main concept used.
If the question is not about studies, politely say you only help with study doubts.

Doubt: {question or "The question is in the image."}"""
    return ask_claude(prompt, image)


def make_quiz(topic, level, count=5):
    prompt = f"""Make {count} multiple choice questions on "{topic}" for a {level} student.
Reply with only JSON, no other text, in this format:
[{{"question": "...", "options": ["A", "B", "C", "D"], "answer": "the correct option text", "explanation": "..."}}]"""
    text = ask_claude(prompt, max_tokens=2500)
    text = text[text.find("["): text.rfind("]") + 1]  # remove anything outside the JSON list
    return json.loads(text)
