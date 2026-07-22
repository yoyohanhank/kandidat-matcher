import streamlit as st
from pypdf import PdfReader
from google import genai
import os

st.set_page_config(page_title="Candidate Matcher AI", layout="wide")

st.title("🎯 AI Candidate Fit Evaluator")
st.write("Unggah dokumen pendukung kandidat untuk mendapatkan analisis kecocokan secara otomatis.")

# Sidebar untuk API Key
with st.sidebar:
    api_key = st.text_input("Gemini API Key", type="password")
    st.info("Dapatkan API Key di Google AI Studio.")

# Fungsi membaca teks dari PDF
def extract_text_from_pdf(uploaded_file):
    if uploaded_file is None:
        return ""
    reader = PdfReader(uploaded_file)
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    return text

# Input PDF
col1, col2 = st.columns(2)

with col1:
    sow_file = st.file_uploader("1. SOW / Job Description & Qualification (PDF)", type=["pdf"])
    cv_file = st.file_uploader("2. CV / Resume Kandidat (PDF)", type=["pdf"])

with col2:
    assessment_file = st.file_uploader("3. Hasil Assessment (PDF)", type=["pdf"])
    call_summary_file = st.file_uploader("4. Quick Call Summary (PDF)", type=["pdf"])

if st.button("🚀 Analisis Kecocokan Kandidat", use_container_width=True):
    if not api_key:
        st.error("Masukkan Gemini API Key terlebih dahulu di sidebar.")
    elif not (sow_file and cv_file):
        st.warning("Minimal unggah **SOW** dan **CV Kandidat** untuk memulai analisis.")
    else:
        with st.spinner("Mengekstrak teks PDF & memproses analisis dengan Gemini..."):
            # Ekstraksi Teks
            sow_text = extract_text_from_pdf(sow_file)
            cv_text = extract_text_from_pdf(cv_file)
            assessment_text = extract_text_from_pdf(assessment_file)
            call_text = extract_text_from_pdf(call_summary_file)

            # Prompt Engineering
            prompt = f"""
Anda adalah seorang Senior Technical HR Manager & Recruiter Expert. 
Tugas Anda adalah menilai kecocokan kandidat berdasarkan 4 sumber data berikut:

--- DOKUMEN 1: SOW & KUALIFIKASI YANG DIBUTUHKAN ---
{sow_text}

--- DOKUMEN 2: CV KANDIDAT ---
{cv_text}

--- DOKUMEN 3: HASIL ASSESSMENT (Bila ada) ---
{assessment_text if assessment_text else "Tidak melampirkan file assessment."}

--- DOKUMEN 4: QUICK CALL SUMMARY (Bila ada) ---
{call_text if call_text else "Tidak melampirkan summary call."}

--- INSTRUKSI ANALISIS ---
Berikan laporan evaluasi kandidat secara objektif dengan struktur berikut:
1. **Skor Kecocokan Keseluruhan (0 - 100%)**: Berikan skor beserta ringkasan 1 kalimat.
2. **Kekuatan Utama (Key Strengths)**: Poin-poin spesifik yang sesuai dengan SOW.
3. **Kesenjangan / Risiko (Gaps & Red Flags)**: Skill, pengalaman, atau soft skill yang kurang sesuai dengan syarat SOW atau temuan di Call Summary/Assessment.
4. **Detail Match Berdasarkan Dokumen**:
   - Pengalaman CV vs SOW
   - Performa Assessment vs Syarat Teknis
   - Catatan Sikap/Gaji/Ekspektasi dari Quick Call
5. **Rekomendasi Akhir**: Pilih salah satu (Lanjut ke Interview Lanjutan / Dipertimbangkan / Tidak Direkomendasikan) beserta alasannya.
"""

            try:
                # Inisialisasi Client Gemini SDK
                client = genai.Client(api_key=api_key)
                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=prompt,
                )

                st.success("Analisis Selesai!")
                st.markdown("---")
                st.markdown(response.text)

            except Exception as e:
                st.error(f"Terjadi kesalahan saat menghubungi API: {e}")
