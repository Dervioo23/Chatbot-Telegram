# Bot Telegram utama - Asisten Dosen

import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes

from telegram.request import HTTPXRequest
import os
import json

from config import TELEGRAM_BOT_TOKEN
from groq_client import get_ai_response
from memory import chat_memory

# Setup logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)


logger = logging.getLogger(__name__)

# =============================================
# CACHE & CONFIGURASI
# =============================================

VIDEO_CACHE_FILE = 'video_cache.json'
video_cache = {}

def load_video_cache():
    global video_cache
    if os.path.exists(VIDEO_CACHE_FILE):
        try:
            with open(VIDEO_CACHE_FILE, 'r') as f:
                video_cache = json.load(f)
        except:
            video_cache = {}

def save_video_cache():
    try:
        with open(VIDEO_CACHE_FILE, 'w') as f:
            json.dump(video_cache, f)
    except Exception as e:
        logger.error(f"Failed to save video cache: {e}")

# Load cache saat startup
load_video_cache()

MATERIALS = {
    "materi_ds": {
        "file": "resources/Pertemuan 1.pdf",
        "summary": "📊 *Ringkasan Materi Data Science*\n\nMateri ini membahas keterkaitan antara perkembangan **Revolusi Industri** dan lahirnya **Sains Data**.\n\n🌍 *Evolusi Industri:*\nRevolusi Industri berkembang dari **Industri 1.0** (mesin uap) hingga **Industri 4.0** yang ditandai dengan integrasi teknologi digital seperti IoT, AI, dan Big Data. Era ini disebut era data karena sistem mampu mengumpulkan dan menganalisis data secara real-time.\n\n💡 *Konsep Big Data:*\nFondasi Sains Data dijelaskan melalui 3 karakteristik utama:\n1. **Volume**: Jumlah data besar.\n2. **Velocity**: Kecepatan tinggi.\n3. **Variety**: Keragaman bentuk data.\n\n🎯 *Definisi & Tujuan:*\nSains Data menggabungkan metode ilmiah, statistika, dan algoritma untuk mengekstraksi insight dari data guna mendukung pengambilan keputusan (storytelling).\n\n🧠 *Keahlian Data Scientist:*\nMencakup statistika, pemrograman, database, pemahaman domain, serta komunikasi dan visualisasi."
    },
    "materi_dl": {
        "file": "resources/deep_learning.pdf",
        "summary": "🧠 *Deep Learning*\n\nDeep Learning adalah bagian dari pembelajaran mesin (Machine Learning) yang terinspirasi oleh struktur dan fungsi otak manusia, yang disebut jaringan saraf tiruan (Artificial Neural Networks)."
    },
    "materi_ml": {
        "file": "resources/BUKU AJAR MACHINE LEARNING.pdf",
        "summary": "🤖 *Ringkasan Materi Machine Learning*\n\nMateri Machine Learning ini disusun sebagai bahan pembelajaran tingkat perguruan tinggi yang sistematis, aplikatif, dan berorientasi praktik.\n\n📚 *Cakupan Materi:*\n1. **Pengenalan Konsep Dasar**: Pengertian, aplikasi di berbagai bidang, jenis algoritma, serta perbedaan supervised vs unsupervised learning.\n2. **Peran Data**: Konsep dataset, teknik pengumpulan, preprocessing, dan pembagian data (training, validation, testing).\n3. **Tipe Machine Learning**: Supervised, Unsupervised, dan Reinforcement Learning.\n4. **Tahapan ML**: Definisi masalah, dataset, training, evaluasi, hingga inference.\n\n🛠 *Implementasi Python:*\n- **Supervised**: Linear Regression, Naïve Bayes, Decision Tree.\n- **Unsupervised**: K-Means Clustering.\n- **Data Mining**: Association Rule & Algoritma Apriori.\n- **Lanjutan**: Neural Network & Backpropagation.\n\nSecara keseluruhan, materi ini dirancang untuk memberikan keseimbangan antara pemahaman konsep, alur metodologis, dan keterampilan implementasi."
    },
    "materi_tkj": {
        "file": "resources/TKJ dan Data Science_ Hubungan yang Sering Diremehkan.pptx",
        "summary": "🔌 *Hubungan TKJ & Data Science*\n\nTKJ (Teknik Komputer dan Jaringan) adalah fondasi utama dari dunia digital modern, termasuk Data Science.\n\n💡 *Poin Utama:*\n- **Data tidak berdiri sendiri**: Disimpan di server/cloud, dikirim melalui jaringan, dan dilindungi oleh sistem keamanan.\n- **Inti Materi TKJ**: Server, jaringan, Linux, keamanan, dan troubleshooting adalah kunci dalam mengelola infrastruktur data.\n- **Kesiapan Lulusan**: Lulusan TKJ lebih siap memahami bagaimana data dikumpulkan, disimpan, dan diproses.\n- **Dasar Scripting**: Kemampuan scripting dan logika sistem di TKJ menjadi dasar kuat untuk belajar Python dan pengolahan data.\n\n✅ *Kesimpulan:*\nTKJ membangun infrastrukturnya, Data Science memanfaatkan datanya. Menguasai keduanya memberikan keunggulan besar di industri digital modern."
    }
}

# =============================================
# COMMAND HANDLERS
# =============================================

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk command /start"""
    user = update.effective_user
    welcome_message = f"""Halo {user.first_name}! 👋

Selamat datang di Bot Asisten Dosen! 🎓

Aku adalah asisten virtual yang siap membantu kamu memahami berbagai materi kuliah. Tanyakan apa saja, dan aku akan berusaha menjelaskan dengan cara yang mudah dipahami! 😊

📚 *Cara Menggunakan:*
• Langsung ketik pertanyaanmu tentang materi kuliah
• Aku akan mengingat percakapan kita dalam sesi ini

📝 *Commands:*
• /start - Tampilkan pesan ini
• /help - Panduan penggunaan
• /reset - Hapus riwayat chat

Yuk, mulai bertanya! Ada materi apa yang ingin kamu pahami? 🤔"""

    await update.message.reply_text(welcome_message, parse_mode='Markdown')
    logger.info(f"User {user.id} ({user.first_name}) started the bot")


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk command /help - Menampilkan Menu Interaktif"""
    keyboard = [
        [InlineKeyboardButton("📚 Materi", callback_data='menu_materi')],
        [InlineKeyboardButton("🎥 Video Data Science", callback_data='video_ds')],
        [InlineKeyboardButton("🎬 Video Kegiatan Sains Data", callback_data='video_kegiatan')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    help_message = """📖 *Menu Bantuan Asisten Dosen*

Silakan pilih topik yang ingin Anda pelajari di bawah ini:"""

    await update.message.reply_text(help_message, reply_markup=reply_markup, parse_mode='Markdown')


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk menangani klik tombol (Callback Query)"""
    query = update.callback_query
    await query.answer()  # Wajib di-answer agar loading indicator hilang
    
    data = query.data
    
    # 1. MENU MATERI
    if data == 'menu_materi':
        keyboard = [
            [InlineKeyboardButton("📊 Data Science", callback_data='materi_ds')],
            [InlineKeyboardButton("🧠 Deep Learning", callback_data='materi_dl')],
            [InlineKeyboardButton("🤖 Machine Learning", callback_data='materi_ml')],
            [InlineKeyboardButton("🔌 TKJ & Data Science", callback_data='materi_tkj')],
            [InlineKeyboardButton("🔙 Kembali ke Menu Utama", callback_data='help_main')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(
            "📚 *Pilih Materi Kuliah:*\n\nSilakan pilih salah satu materi di bawah ini untuk mendapatkan modul PDF dan ringkasannya.",
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )

    # 2. SUB-MENU: KIRIM FILE & RINGKASAN
    elif data in MATERIALS:
        material = MATERIALS[data]
        file_path = material["file"]
        summary = material["summary"]
        
        # Kirim Ringkasan dulu
        await query.message.reply_text(summary, parse_mode='Markdown')
        
        # Cek apakah file ada, lalu kirim
        if os.path.exists(file_path):
            try:
                await query.message.reply_text("⏳ Sedang mengirim file materi...")
                await query.message.reply_document(
                    document=open(file_path, 'rb'),
                    filename=os.path.basename(file_path),
                    caption=f"Panduan Lengkap: {os.path.basename(file_path)}"
                )
            except Exception as e:
                logger.error(f"Gagal kirim file: {e}")
                await query.message.reply_text("❌ Maaf, gagal mengirim file. Terjadi kesalahan sistem.")
        else:
            await query.message.reply_text(
                "⚠️ *File PDF belum tersedia.*\n\nMohon maaf, file materi ini belum diunggah ke server. Silakan hubungi admin.",
                parse_mode='Markdown'
            )
            
        # Tampilkan opsi kembali setelah kirim materi
        keyboard = [[InlineKeyboardButton("🔙 Kembali ke Materi", callback_data='menu_materi')]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.message.reply_text("Ingin baca materi lain?", reply_markup=reply_markup)

    # 3. MENU VIDEO
    elif data == 'video_ds':
        video_link = "https://www.instagram.com/reel/DHik-D4vLy7/?igsh=NjJsbnZieW4wcGcw"
        await query.message.reply_text(
            f"🎥 *Video Promosi Data Science*\n\nSimak video berikut di Instagram:\n{video_link}",
            parse_mode='Markdown'
        )
    
    elif data == 'video_kegiatan':
        video_link = "https://www.instagram.com/reel/DDi2B9sv-k5/?igsh=MWg0cDNmcjBmN3Jucw=="
        await query.message.reply_text(
            f"🎬 *Video Kegiatan Sains Data*\n\nDokumentasi kegiatan mahasiswa Sains Data:\n{video_link}",
            parse_mode='Markdown'
        )

    # 4. KEMBALI KE MAIN MENU
    elif data == 'help_main':
        keyboard = [
            [InlineKeyboardButton("📚 Materi", callback_data='menu_materi')],
            [InlineKeyboardButton("🎥 Video Data Science", callback_data='video_ds')],
            [InlineKeyboardButton("🎬 Video Kegiatan Sains Data", callback_data='video_kegiatan')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(
            "📖 *Menu Bantuan Asisten Dosen*\n\nSilakan pilih topik yang ingin Anda pelajari:",
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )


async def reset_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk command /reset"""
    user_id = update.effective_user.id
    chat_memory.clear_history(user_id)
    
    reset_message = """🔄 Riwayat chat berhasil dihapus!

Percakapan dimulai dari awal. Silakan bertanya apa saja! 😊"""
    
    await update.message.reply_text(reset_message)
    logger.info(f"User {user_id} reset their chat history")


# =============================================
# MESSAGE HANDLER
# =============================================

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk pesan teks biasa"""
    user = update.effective_user
    user_id = str(user.id)
    user_message = update.message.text
    
    logger.info(f"Message from {user.first_name} ({user_id}): {user_message[:50]}...")
    
    # Tampilkan typing indicator
    try:
        await context.bot.send_chat_action(chat_id=update.effective_chat.id, action='typing')
    except Exception:
        pass  # Ignore typing indicator errors
    
    # Ambil chat history user
    chat_history = chat_memory.get_history(user_id)
    
    # Dapatkan respons dari Groq AI
    ai_response = get_ai_response(user_message, chat_history)
    
    # Simpan percakapan ke memory
    chat_memory.add_exchange(user_id, user_message, ai_response)
    
    # Kirim respons ke user
    # Telegram memiliki limit 4096 karakter per pesan
    try:
        if len(ai_response) > 4000:
            # Split pesan jika terlalu panjang
            for i in range(0, len(ai_response), 4000):
                await update.message.reply_text(ai_response[i:i+4000])
        else:
            await update.message.reply_text(ai_response)
        
        logger.info(f"Response sent to {user.first_name} ({user_id})")
    except Exception as e:
        logger.error(f"Failed to send response: {e}")


# =============================================
# ERROR HANDLER
# =============================================

async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk error"""
    error_msg = str(context.error)
    
    # Ignore connection errors (network issues)
    if "ConnectError" in error_msg or "NetworkError" in error_msg:
        logger.warning(f"Network error (will retry): {error_msg[:100]}")
        return  # Don't send error message to user for network issues
    
    logger.error(f"Error occurred: {context.error}")
    
    if update and update.effective_message:
        try:
            error_message = "Maaf, terjadi kesalahan. Silakan coba lagi nanti ya! 😅"
            await update.effective_message.reply_text(error_message)
        except Exception:
            pass  # Ignore if we can't send error message


# =============================================
# MAIN FUNCTION
# =============================================

def main():
    """Fungsi utama untuk menjalankan bot"""
    print("=" * 50)
    print("[BOT] Asisten Dosen")
    print("=" * 50)
    print("Memulai bot...")
    print("[INFO] Menghubungkan ke Telegram API (mohon tunggu)...")
    
    # Custom request dengan timeout yang lebih toleran
    request = HTTPXRequest(
        connection_pool_size=8,
        read_timeout=300.0,
        write_timeout=300.0,
        connect_timeout=300.0,
        pool_timeout=300.0,
    )
    
    # Buat aplikasi bot dengan custom request
    application = (
        Application.builder()
        .token(TELEGRAM_BOT_TOKEN)
        .request(request)
        .get_updates_request(request)
        .build()
    )
    
    # Tambahkan command handlers
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("reset", reset_command))

    # Tambahkan CallbackQueryHandler untuk tombol interaktif
    application.add_handler(CallbackQueryHandler(button_handler))
    
    # Tambahkan message handler untuk pesan teks
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    # Tambahkan error handler
    application.add_error_handler(error_handler)
    
    # Jalankan bot dengan retry mechanism
    print("[OK] Bot berhasil dimulai!")
    print("[INFO] Buka Telegram dan chat dengan @asisten_dosen_bot")
    print("[INFO] Tekan Ctrl+C untuk menghentikan bot")
    print("=" * 50)
    
    # run_polling dengan bootstrap_retries untuk retry saat gagal koneksi awal
    application.run_polling(
        allowed_updates=Update.ALL_TYPES,
        drop_pending_updates=True,
        poll_interval=2.0,
        timeout=60,
        bootstrap_retries=5,  # Retry 5 kali jika gagal koneksi awal
    )


if __name__ == "__main__":
    main()


