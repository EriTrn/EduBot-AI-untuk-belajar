import os
import streamlit as st
from dotenv import load_dotenv

def init_app():
    """Inisialisasi konfigurasi dasar dan session state"""
    load_dotenv()
    
    # Cek API Key
    if not os.getenv("GOOGLE_API_KEY"):
        st.error("⚠️ GOOGLE_API_KEY tidak ditemukan! Harap cek file .env Anda.")
        st.stop()

    # Inisialisasi Session State Dasar
    if "step" not in st.session_state:
        st.session_state["step"] = 1
    if "selected_subject" not in st.session_state:
        st.session_state["selected_subject"] = None
    if "mode" not in st.session_state:
        st.session_state["mode"] = "Belajar" 

    # Inisialisasi Session State Ujian
    if "quiz_state" not in st.session_state:
        st.session_state["quiz_state"] = "SETUP" 
    if "quiz_config" not in st.session_state:
        st.session_state["quiz_config"] = {} 
    if "quiz_data" not in st.session_state:
        st.session_state["quiz_data"] = []
    if "current_q_num" not in st.session_state:
        st.session_state["current_q_num"] = 0
    if "start_time" not in st.session_state:
        st.session_state["start_time"] = None
    if "current_question_text" not in st.session_state:
        st.session_state["current_question_text"] = None
    if "final_report" not in st.session_state:
        st.session_state["final_report"] = None
    
    # State untuk Chat History Belajar
    if "chat_history" not in st.session_state:
        st.session_state["chat_history"] = []

def reset_quiz():
    """Reset data ujian"""
    st.session_state["quiz_state"] = "SETUP"
    st.session_state["quiz_data"] = []
    st.session_state["current_q_num"] = 0
    st.session_state["start_time"] = None
    st.session_state["current_question_text"] = None
    st.session_state["final_report"] = None