# 🎓 EduBot Pintar - AI Tutor & Exam System

**EduBot Pintar** adalah aplikasi asisten belajar cerdas berbasis **Streamlit** dan **Google Gemini (AI)**. Aplikasi ini dirancang khusus untuk membantu siswa dalam mata pelajaran **Sains** (Fisika, Kimia, Biologi) dan **Matematika**.

Aplikasi ini memiliki dua mode utama: **Mode Belajar** (untuk diskusi interaktif) dan **Mode Ujian** (simulasi tes dengan penilaian otomatis yang ketat).

---

## 🌟 Fitur Unggulan

### 1. 🧠 Kecerdasan Buatan Terfokus (Subject Guardrails)

- **Topik Terbatas:** AI diprogram secara ketat untuk **hanya** menjawab pertanyaan seputar Sains atau Matematika sesuai pilihan user.
- **Penolakan Otomatis:** AI akan menolak pertanyaan di luar konteks (seperti politik, film, resep masakan) dengan sopan.

### 2. 📝 Sistem Ujian & Kuis (Exam Mode)

- **Dua Tipe Soal:**
  - **Pilihan Ganda:** Antarmuka tombol A/B/C/D/E (tanpa mengetik).
  - **Essay:** Kolom isian teks uraian.
- **Timer Real-time:** Batas waktu otomatis 60 menit. Ujian tertutup paksa jika waktu habis.
- **Penilaian Logis:**
  - Skor dihitung berdasarkan: `(Jumlah Benar / Total Soal) * 100`.
  - Jika user menyerah di tengah jalan, sisa soal dianggap salah (nilai nol).
- **Feedback Motivasi:** AI memberikan penyemangat berbeda untuk nilai sempurna (100), rata-rata (50-95), atau rendah (<50).

### 3. 📂 Struktur Kode Modular

- Kode dipecah menjadi modul-modul terpisah (`ui`, `ai_logic`, `config`) agar mudah dikembangkan dan dirawat (_maintainable_).

---

## 🛠️ Teknologi yang Digunakan

- **[Streamlit](https://streamlit.io/)**: Framework UI Web.
- **[LangChain](https://www.langchain.com/)**: Orkestrasi LLM.
- **[Google Generative AI (Gemini)](https://ai.google.dev/)**: Model AI (menggunakan `gemini-3-flash`).
- **Python**: Bahasa pemrograman utama.

---

## 📂 Struktur Folder

```text
EduBot-Pintar/
├── .env                  # (RAHASIA) Menyimpan API Key
├── .gitignore            # Daftar file yang diabaikan Git
├── requirements.txt      # Daftar library Python
├── main.py               # 🚀 File Utama (Jalankan ini)
├── README.md             # Dokumentasi Proyek
└── modules/              # Folder Modul Logika
    ├── __init__.py
    ├── config.py         # Konfigurasi Session State & Env
    ├── ai_logic.py       # Otak AI (Prompting & Grading)
    └── ui.py             # Tampilan Antarmuka (Frontend)
```
