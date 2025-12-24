import streamlit as st
from modules.config import init_app
from modules.ui import render_landing_page, render_sidebar, render_study_mode, render_quiz_mode

# 1. Konfigurasi Halaman
st.set_page_config(page_title="EduBot Pintar", layout="wide")

# 2. Inisialisasi App
init_app()

# 3. Logika Navigasi Halaman
if st.session_state["step"] == 1:
    render_landing_page()

elif st.session_state["step"] == 2:
    render_sidebar()
    current_mode = st.session_state["mode"]
    
    if "Belajar" in current_mode:
        render_study_mode()
    else:
        render_quiz_mode()