import os

import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=api_key)

model = genai.GenerativeModel("gemini-3-flash-preview")


def ask_gemini(prompt, generation_config=None):
    if not api_key:
        raise ValueError("GEMINI_API_KEY is not set in environment variables.")

    response = model.generate_content(
        prompt,
        generation_config=generation_config
    )
    return response.text