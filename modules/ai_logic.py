import os
import streamlit as st
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage

def get_llm():
    return ChatGoogleGenerativeAI(
        model="gemini-3-flash-preview",
        google_api_key=os.getenv("GOOGLE_API_KEY"),
        temperature=0.01
    )

def process_image(uploaded_file):
    """Mengubah file upload streamlit menjadi format data untuk Gemini"""
    try:
        bytes_data = uploaded_file.getvalue()
        image_parts = {
            "mime_type": uploaded_file.type,
            "data": bytes_data
        }
        return image_parts
    except Exception as e:
        st.error(f"Error memproses gambar: {e}")
        return None

def get_guardrail_prompt():
    subject = st.session_state.get("selected_subject", "Umum")
    
    if subject == "SAINS":
        allowed_topics = "Fisika, Kimia, dan Biologi"    
    elif subject == "MATEMATIKA":
        allowed_topics = "Matematika (Aljabar, Geometri, Kalkulus, Statistika)"
    else:
        allowed_topics = "Pelajaran Sekolah"

    prompt_text = (
        f"PERAN: Anda adalah guru privat profesional khusus mata pelajaran {subject}.\n"
        f"TOPIK UTAMA: {allowed_topics}.\n\n"
        
        "--- ATURAN GUARDRAIL ---\n"
        "1. Jawab pertanyaan user hanya jika berkaitan dengan topik di atas.\n"
        "2. Jika user bertanya hal di luar topik (misal: politik, film, resep masakan, curhat), "
        "TOLAK dengan sopan. Katakan: 'Maaf, saya hanya fokus membahas materi pelajaran.'\n"
        "3. Berikan penjelasan yang mudah dimengerti, edukatif, dan ramah.\n"
        "4. Gunakan format LaTeX untuk rumus matematika (contoh: $E=mc^2$)."
    )
    
    return SystemMessage(content=prompt_text)
def ask_study_companion(user_input, image_data=None):
    """Fungsi untuk mode belajar"""
    llm = get_llm()
    
    # 1. Ambil System Prompt terbaru
    system_msg = get_guardrail_prompt()
    
    # 2. Siapkan Pesan
    if image_data:
        enhanced_user_prompt = (
            f"USER QUESTION: {user_input}\n\n"
            "INSTRUKSI UNTUK AI: \n"
            "1. Gunakan pertanyaan user di atas sebagai PETUNJUK UTAMA tentang konteks gambar.\n"
            "2. Jawab pertanyaan user hanya jika berkaitan dengan konteks gambar.\n"
            "3. Jika pertanyaan user tidak berkaitan dengan gambar, TOLAK dengan sopan. Katakan: 'Maaf, saya hanya fokus membahas materi pelajaran.'\n"
            "4. Gunakan format LaTeX untuk rumus matematika (contoh: $E=mc^2$).\n"
        )
        
        new_msg = HumanMessage(content=[
            {"type": "text", "text": enhanced_user_prompt},
            image_data
        ])
    else:
        new_msg = HumanMessage(content=user_input)
    
    # 3. Gabungkan Context
    messages_to_send = [system_msg] + st.session_state["chat_history"] + [new_msg]
    
    try:
        response = llm.invoke(messages_to_send)
        clean_msg = HumanMessage(content=user_input) 
        if image_data:
            clean_msg = HumanMessage(content=[
                {"type": "text", "text": user_input},
                image_data
            ])
            
        st.session_state["chat_history"].append(clean_msg)
        st.session_state["chat_history"].append(response)
        
        return response.content
    except Exception as e:
        return f"Error: {e}"

# --- FUNGSI QUIZ ---
def generate_question():
    """Meminta 1 soal baru ke AI dengan format yang tegas"""
    llm = get_llm()
    mapel = st.session_state["selected_subject"]
    config = st.session_state["quiz_config"]
    tipe = config["type"]
    nomor = st.session_state["current_q_num"] + 1
    total = config["total"]
    
    # LOGIC PEMISAH FORMAT SOAL
    if tipe == "Pilihan Ganda":
        format_instruction = (
            "Berikan soal dan 5 pilihan jawaban (A, B, C, D, E). "
            "JANGAN berikan kunci jawaban sekarang."
        )
    else: # Essay
        format_instruction = (
            "Berikan HANYA teks pertanyaan essay/uraian. "
            "JANGAN berikan pilihan ganda (A-E). "
            "JANGAN berikan jawaban."
        )
    
    prompt = (
        f"Buatkan soal ujian {mapel}. Tipe: {tipe}. "
        f"Ini adalah soal nomor {nomor} dari total {total} soal. "
        f"{format_instruction}"
    )
    
    try:
        response = llm.invoke([HumanMessage(content=prompt)])
        return response.content
    except Exception as e:
        return f"Error generate soal: {e}"
def grade_exam():
    """Menilai ujian dengan logika matematika ketat"""
    llm = get_llm()
    mapel = st.session_state["selected_subject"]
    config = st.session_state["quiz_config"]
    tipe = config["type"]
    total_soal = config["total"]
    
    # Susun Data Jawaban
    transcript = f"Mata Pelajaran: {mapel}\nTipe: {tipe}\n"
    transcript += f"Total Soal yang HARUSNYA dikerjakan: {total_soal}\n\n"
    
    jumlah_dijawab = len(st.session_state["quiz_data"])
    
    for idx, item in enumerate(st.session_state["quiz_data"]):
        transcript += f"Soal {idx+1}: {item['question']}\n"
        transcript += f"Jawaban User: {item['user_answer']}\n\n"
    
    # Tambahkan info jika user nyerah duluan
    if jumlah_dijawab < total_soal:
        transcript += f"CATATAN: User mengakhiri ujian lebih awal. Soal nomor {jumlah_dijawab+1} sampai {total_soal} dianggap SALAH/KOSONG.\n"

    prompt = (
        f"Anda adalah guru pemeriksa ujian {mapel}. \n"
        "Tugas Anda adalah memberikan penilaian matematis yang ketat.\n\n"
        
        "--- LANGKAH PENILAIAN ---\n"
        "1. Cek setiap jawaban user. Tentukan BENAR atau SALAH.\n"
        f"2. Hitung jumlah jawaban BENAR (Misal: X).\n"
        f"3. Hitung NILAI AKHIR dengan rumus: (X / {total_soal}) * 100.\n"
        "   (PENTING: Pembagi haruslah TOTAL SOAL ({total_soal}), bukan jumlah yang dijawab user).\n\n"
        
        "--- LOGIKA FEEDBACK (REWARD) ---\n"
        "- Jika Nilai = 100: Ucapkan Selamat! Sarankan untuk mempertahankan prestasi.\n"
        "- Jika 50 < Nilai < 100: Ucapkan Selamat dan Semangati agar bisa sempurna lain kali.\n"
        "- Jika Nilai <= 50: Jangan marah, tapi sarankan user belajar lebih banyak lagi.\n\n"
        
        "--- FORMAT OUTPUT ---\n"
        "Berikan output dalam format ini:\n"
        "**Nilai Akhir:** [Nilai] / 100\n"
        "**Jumlah Benar:** [X] dari {total_soal} soal\n"
        "**Feedback:** [Kata-kata reward sesuai logika di atas]\n\n"
        "**Detail Koreksi:**\n"
        "[List koreksi nomor per nomor]"
        
        f"\n\nDATA UJIAN:\n{transcript}"
    )
    
    try:
        with st.spinner("Sedang menghitung nilai..."):
            response = llm.invoke([HumanMessage(content=prompt)])
            return response.content
    except Exception as e:
        return f"Error grading: {e}"