# Modul untuk berkomunikasi dengan Groq AI API

from groq import Groq
from config import GROQ_API_KEY, GROQ_MODEL, MAX_TOKENS, TEMPERATURE, SYSTEM_PROMPT


class GroqClient:
    """Client untuk berinteraksi dengan Groq AI API."""
    
    def __init__(self):
        """Inisialisasi Groq client dengan API key."""
        self.client = Groq(api_key=GROQ_API_KEY)
        self.model = GROQ_MODEL
    
    def get_response(self, user_message: str, chat_history: list = None) -> str:
        """
        Mendapatkan respons dari Groq AI.
        
        Args:
            user_message: Pesan dari user
            chat_history: Riwayat percakapan sebelumnya (opsional)
        
        Returns:
            Respons dari AI
        """
        try:
            # Bangun messages dengan system prompt
            messages = [
                {"role": "system", "content": SYSTEM_PROMPT}
            ]
            
            # Tambahkan chat history jika ada
            if chat_history:
                messages.extend(chat_history)
            
            # Tambahkan pesan user saat ini
            messages.append({"role": "user", "content": user_message})
            
            # Kirim request ke Groq API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=MAX_TOKENS,
                temperature=TEMPERATURE
            )
            
            # Ambil respons dari AI
            ai_response = response.choices[0].message.content
            return ai_response
        
        except Exception as e:
            error_message = f"Maaf, terjadi kesalahan saat memproses pesanmu: {str(e)} 😅"
            print(f"[ERROR] Groq API Error: {e}")
            return error_message


# Singleton instance
groq_client = GroqClient()


def get_ai_response(user_message: str, chat_history: list = None) -> str:
    """
    Fungsi helper untuk mendapatkan respons AI.
    
    Args:
        user_message: Pesan dari user
        chat_history: Riwayat percakapan (opsional)
    
    Returns:
        Respons dari AI
    """
    return groq_client.get_response(user_message, chat_history)
