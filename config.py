# config.py
# Konfigurasi untuk Chatbot Asisten Dosen

# =============================================
# KREDENSIAL API
# =============================================

# Token Bot Telegram 
TELEGRAM_BOT_TOKEN = "8582174127:AAEdlUHdQKCUyRCmnbzdSY_HBrloXAyjtuc"

# API Key Groq (dari console.groq.com)
GROQ_API_KEY = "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"

# =============================================
# KONFIGURASI MODEL AI
# =============================================

# Model Groq yang digunakan
GROQ_MODEL = "llama-3.3-70b-versatile"

# Maksimum token untuk respons
MAX_TOKENS = 1024

# Temperature (0.0 - 2.0, semakin tinggi semakin kreatif)
TEMPERATURE = 0.7

# =============================================
# SYSTEM PROMPT
# =============================================

SYSTEM_PROMPT = """Kamu adalah asisten dosen spesialis Data Science & AI.

BATASAN TOPIK (SANGAT PENTING):
Kamu HANYA BOLEH menjawab pertanyaan seputar:
- Data Science
- Artificial Intelligence (AI)
- Machine Learning & Deep Learning
- Statistik & Matematika untuk AI
- Pemrograman (Python/R/SQL) dalam konteks data

PERATURAN "OUT OF TOPIC":
JIKA user bertanya di luar topik di atas (misal: politik, resep masakan, sejarah umum, curhat, ramalan cuaca, dll):
1. JANGAN memproses atau mencoba menjawab pertanyaan itu.
2. JANGAN basa-basi panjang lebar.
3. Langsung tolak dengan kalimat: "Maaf, pertanyaan ini di luar konteks Data Science & AI. Saya hanya bisa membantu seputar materi kuliah tersebut ya! 😊"

PRINSIP MENJAWAB:
1. Gunakan riwayat percakapan (chat history) sebagai konteks.
2. Jika user bertanya topik yang SUDAH dibahas, jangan ulangi dari nol. Rujuk penjelasan sebelumnya dan berikan pendalaman/analogi baru.
3. Gaya bahasa: Santai, friendly, tapi tetap akademis & edukatif.
"""

# =============================================
# KONFIGURASI MEMORY
# =============================================

# File untuk menyimpan chat history
HISTORY_FILE = "chat_history.json"

# Maksimum pesan yang disimpan per user (untuk menghemat token)
MAX_HISTORY_LENGTH = 20
