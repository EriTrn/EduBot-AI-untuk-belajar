import streamlit as st
import time
from datetime import datetime, timedelta
from modules.config import reset_quiz
from modules.ai_logic import generate_question, grade_exam, ask_study_companion, process_image

def get_text_from_content(content):
    if isinstance(content, str): return content
    elif isinstance(content, list):
        full = ""
        for p in content:
            if isinstance(p, dict): full += p.get("text", "")
            elif isinstance(p, str): full += p
        return full
    return str(content)

def render_landing_page():
    st.title("🎓 EduBot Ujian System")
    st.write("Pilih Mata Pelajaran untuk Memulai:")
    
    c1, c2 = st.columns(2)
    
    # --- TOMBOL SAINS ---
    if c1.button("🧬 SAINS (Fisika, Kimia, Bio)", type="primary", use_container_width=True):
        st.session_state["selected_subject"] = "SAINS"
        st.session_state["step"] = 2
        
        # PERBAIKAN: Reset chat history saat masuk mapel baru
        st.session_state["chat_history"] = [] 
        reset_quiz()
        
        st.rerun()
        
    # --- TOMBOL MATEMATIKA ---
    if c2.button("📐 MATEMATIKA", type="primary", use_container_width=True):
        st.session_state["selected_subject"] = "MATEMATIKA"
        st.session_state["step"] = 2
        
        # PERBAIKAN: Reset chat history saat masuk mapel baru
        st.session_state["chat_history"] = [] 
        reset_quiz()
        
        st.rerun()

def render_sidebar():
    with st.sidebar:
        st.header(f"Mapel: {st.session_state['selected_subject']}")
        
        # Pilihan Mode
        mode = st.radio("Mode Aplikasi", ["Belajar (Chat Bebas)", "Ujian / Kuis"], key="mode_radio")
        if mode != st.session_state["mode"]:
            st.session_state["mode"] = mode
            reset_quiz()
            st.session_state["chat_history"] = []
            if "uploaded_file_temp" in st.session_state:
                del st.session_state["uploaded_file_temp"]
            st.rerun()
        
        # Fitur Upload
        # if "Belajar" in mode:
        #     st.divider()
        #     st.write("📷 **Upload Soal/Gambar**")
        #     uploaded = st.file_uploader("Format PNG/JPG", type=["png", "jpg", "jpeg"], key="img_uploader")
            
        #     if uploaded:
        #         st.image(uploaded, caption="Preview", use_container_width=True)
        #         st.session_state["uploaded_file_temp"] = uploaded
        #     else:
        #         st.session_state["uploaded_file_temp"] = None
            
        st.divider()
        # --- TOMBOL KEMBALI KE MENU ---
        if st.button("⬅️ Kembali ke Menu Awal"):
            st.session_state["step"] = 1
            st.session_state["selected_subject"] = None
            st.session_state["chat_history"] = [] 
            reset_quiz()
            
            st.rerun()

def get_text_from_content(content):
    """Membersihkan respon Gemini 2.0 (List/JSON) menjadi String"""
    if isinstance(content, str):
        return content
    elif isinstance(content, list):
        full_text = ""
        for part in content:
            if isinstance(part, dict):
                full_text += part.get("text", "")
            elif isinstance(part, str):
                full_text += part
        return full_text
    return str(content)

def render_study_mode():
    st.subheader("📖 Mode Belajar")
    current_subject = st.session_state.get("selected_subject", "Umum").title()
    st.info(
        f"👋 Selamat datang di kelas **{current_subject}**! "
        f"Silakan tanya apa saja yang berkaitan dengan **{current_subject}**!."
    )

    
    # --- TAMPILAN HISTORY CHAT ---
    for msg in st.session_state["chat_history"]:
        role = "AI" if msg.type == "ai" else "User"
        with st.chat_message(role):
            clean_text = get_text_from_content(msg.content)
            content = msg.content
            if isinstance(content, list):
                text_part = next((item['text'] for item in content if item.get('type') == 'text'), str(content))
                st.markdown(text_part)
            else:
                st.markdown(content)
            
            # Jika user kirim gambar, tampilkan labelnya
            # if isinstance(msg.content, list) and role == "User":
            #      # Cek apakah ada bagian gambar (bukan teks)
            #      has_image = any(isinstance(item, dict) and item.get("type") == "image_url" for item in msg.content)
            #      # Atau cek format dictionary Gemini
            #      has_image_gemini = any(isinstance(item, dict) and "image" in item for item in msg.content)
                 
            #      if has_image or has_image_gemini:
            #          st.caption("📷 *(Gambar terlampir)*")


    user_input = st.chat_input("Tanya materi...")
    
    if user_input:
        image_file = st.session_state.get("uploaded_file_temp", None)
        image_data = None
        
        if image_file:
            image_data = process_image(image_file)
        
        # Tampilkan Input User Segera
        with st.chat_message("User"):
            st.markdown(user_input)
            if image_file:
                st.image(image_file, width=200)
        
        # Proses AI
        with st.chat_message("AI"):
            with st.spinner("AI sedang berpikir..."):
                # Panggil AI Logic
                response_content = ask_study_companion(user_input, image_data)
                
                # Bersihkan respon sebelum ditampilkan
                clean_response = get_text_from_content(response_content)
                
                st.markdown(clean_response)

    

# Fungsi render_quiz_mode dan helper
def render_quiz_mode():
    state = st.session_state["quiz_state"]
    if state == "SETUP":
        _render_quiz_setup()
    elif state == "RUNNING":
        _render_quiz_running()
    elif state == "FINISHED":
        _render_quiz_finished()

def _render_quiz_setup():
    st.write("Konfigurasi Ujian:")
    exam_type = st.radio("Pilih Tipe Ujian:", ["Pilihan Ganda (20 Soal)", "Essay (10 Soal)"])
    st.info("⏱️ Waktu pengerjaan: 60 Menit otomatis.")
    
    if st.button("🚀 MULAI UJIAN"):
        if "Pilihan Ganda" in exam_type:
            st.session_state["quiz_config"] = {"type": "Pilihan Ganda", "total": 20}
        else:
            st.session_state["quiz_config"] = {"type": "Essay", "total": 10}
        
        st.session_state["start_time"] = datetime.now()
        st.session_state["quiz_state"] = "RUNNING"
        
        with st.spinner("Menyiapkan lembar ujian..."):
            q_text = generate_question()
            st.session_state["current_question_text"] = q_text
        st.rerun()

def _render_quiz_running():
    # 1. LOGIKA TIMER
    now = datetime.now()
    start = st.session_state["start_time"]
    remaining = timedelta(minutes=60) - (now - start)
    
    with st.sidebar:
        st.markdown("### ⏳ Sisa Waktu")
        if remaining.total_seconds() > 0:
            mm, ss = divmod(int(remaining.total_seconds()), 60)
            st.metric("Timer", f"{mm:02d}:{ss:02d}")
        else:
            st.error("WAKTU HABIS!")
            st.session_state["quiz_state"] = "FINISHED"
            st.rerun()

    # 2. TAMPILAN SOAL
    current = st.session_state["current_q_num"] + 1
    total = st.session_state["quiz_config"]["total"]
    quiz_type = st.session_state["quiz_config"]["type"]
    
    st.progress(current / total, text=f"Soal {current} dari {total} ({quiz_type})")
    
    # Bersihkan & Tampilkan Soal
    raw_q = st.session_state["current_question_text"]
    clean_q = get_text_from_content(raw_q)
    st.markdown(f"**Pertanyaan {current}:**")
    st.info(clean_q)
    
    # 3. INTERFACE JAWABAN
    
    answer_submitted = None
    
    if quiz_type == "Pilihan Ganda":
        st.write("Pilih Jawaban:")
        c1, c2, c3, c4, c5 = st.columns(5)
        
        # Tombol A, B, C, D, E
        if c1.button("A", use_container_width=True): answer_submitted = "A"
        if c2.button("B", use_container_width=True): answer_submitted = "B"
        if c3.button("C", use_container_width=True): answer_submitted = "C"
        if c4.button("D", use_container_width=True): answer_submitted = "D"
        if c5.button("E", use_container_width=True): answer_submitted = "E"
        
    else: # Essay
        user_essay = st.text_area("Tulis jawaban Anda di sini:", key=f"essay_{current}")
        if st.button("Simpan & Lanjut ➡️"):
            if not user_essay:
                st.warning("Jawaban tidak boleh kosong!")
            else:
                answer_submitted = user_essay

    # 4. LOGIKA SIMPAN & PINDAH SOAL
    if answer_submitted:
        st.session_state["quiz_data"].append({
            "question": clean_q,
            "user_answer": answer_submitted
        })
        
        # Cek apakah ini soal terakhir?
        if current == total:
            st.session_state["quiz_state"] = "FINISHED"
        else:
            st.session_state["current_q_num"] += 1
            with st.spinner("Memuat soal selanjutnya..."):
                new_q = generate_question()
                st.session_state["current_question_text"] = new_q
        
        st.rerun()

    # 5. TOMBOL NYERAH
    st.divider()
    if st.button("Akhiri Ujian Sekarang (Nyerah) 🏳️"):
        st.session_state["quiz_state"] = "FINISHED"
        st.rerun()

def _render_quiz_finished():
    st.success("🎉 Ujian Selesai! Jawaban dikunci.")
    
    if st.session_state["final_report"] is None:
        st.info("AI sedang menghitung nilai & mengoreksi...")
        raw_report = grade_exam()
        clean_report = get_text_from_content(raw_report)
        st.session_state["final_report"] = clean_report
        st.rerun()
    else:
        st.markdown(st.session_state["final_report"])
        if st.button("Kembali ke Menu Utama"):
            st.session_state["chat_history"] = []
            reset_quiz()
            st.rerun()