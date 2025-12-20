import os
import streamlit as st
from langchain_google_genai import ChatGoogleGenerativeAI 
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from dotenv import load_dotenv
# --- KONFIGURASI AWAL ---

# 1. Load environment variables dari file .env
# Ini akan mencari file bernama .env dan memuat isinya ke sistem
load_dotenv()

st.title("SainsBotKu ⚛️🧬🧪")
st.caption("Asisten Belajar Fisika, Biologi, dan Kimia")

# 2. Ambil Google API Key
google_api_key = os.getenv("GOOGLE_API_KEY")

if not google_api_key:
    st.error("⚠️ GOOGLE_API_KEY tidak ditemukan! Cek file .env Anda.")
    st.stop()

# --- INISIALISASI LLM ---
llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    google_api_key=google_api_key,
    temperature=0.7 # Kreativitas jawaban (0.0 - 1.0)
)
# --- SESSION STATE & SYSTEM PROMPT ---

# Bikin chat history kosong jika belum ada di session state
if "chat_history" not in st.session_state:
    system_instruction = (
        "You are an expert academic tutor specializing strictly in Physics, Biology, and Chemistry. "
        "Your goal is to help users understand concepts, formulas, and theories in these three subjects. "
        "\n\n"
        "GUARDRAILS:"
        "1. If the user asks about Physics, Biology, or Chemistry, answer helpfully and accurately."
        "2. If the user asks about ANY other topic (e.g., cooking, programming, history, politics), "
        "you MUST refuse to answer."
        "3. When refusing, reply specifically with: 'Maaf, saya hanya bisa menjawab pertanyaan seputar Fisika, Biologi, dan Kimia.'"
    )
    
    st.session_state["chat_history"] = [
        SystemMessage(content=system_instruction)
    ]
    
    st.session_state["chat_history"] = [
        SystemMessage(content=system_instruction)
    ]

# --- TAMPILAN CHAT (FRONTEND) ---

for chat in st.session_state["chat_history"]:
    if isinstance(chat, SystemMessage):
        continue
    role = "User" if isinstance(chat, HumanMessage) else "AI"
    with st.chat_message(role):
        st.markdown(chat.content)

# --- LOGIKA INPUT & RESPON (BACKEND) ---

user_chat = st.chat_input("Tanya materi sains di sini...")

if user_chat:
    with st.chat_message("User"):
        st.markdown(user_chat)
    
    st.session_state["chat_history"].append(HumanMessage(content=user_chat))

    try:
        with st.spinner("AI sedang berpikir..."):
            response = llm.invoke(st.session_state["chat_history"])
        
        st.session_state["chat_history"].append(response)

        with st.chat_message("AI"):
            st.markdown(response.content)
            
    except Exception as e:
        st.error(f"Terjadi kesalahan koneksi ke Google Gemini: {e}")