import os
import streamlit as st
from google import genai

def ask_gemini(prompt: str, context=None) -> str:
    # Взима API ключа от Streamlit Secrets или от системните променливи
    api_key = st.secrets.get("GEMINI_API_KEY") or os.getenv("GEMINI_API_KEY")
    
    if not api_key:
        return "Грешка: Липсва GEMINI_API_KEY в настройките (Secrets)."

    client = genai.Client(api_key=api_key)

    # Обединява въпроса и втория аргумент (ако има подаден контекст/история)
    full_prompt = f"{context}\n\n{prompt}" if context else prompt

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=full_prompt,
    )
    return response.text
