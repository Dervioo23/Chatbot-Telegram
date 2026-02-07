# Modul untuk mengelola chat history (memory) per user

import json
import os
from typing import Dict, List
from config import HISTORY_FILE, MAX_HISTORY_LENGTH


class ChatMemory:
    """Mengelola chat history untuk setiap user."""
    
    def __init__(self):
        """Inisialisasi memory dan load history dari file."""
        self.history_file = HISTORY_FILE
        self.histories: Dict[str, List[dict]] = {}
        self._load_from_file()
    
    def _load_from_file(self):
        """Load chat history dari file JSON."""
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    self.histories = json.load(f)
                print(f"[INFO] Chat history loaded from {self.history_file}")
            except Exception as e:
                print(f"[WARNING] Gagal load history: {e}")
                self.histories = {}
        else:
            print(f"[INFO] No existing history file found, starting fresh")
            self.histories = {}
    
    def _save_to_file(self):
        """Simpan chat history ke file JSON."""
        try:
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(self.histories, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"[ERROR] Gagal menyimpan history: {e}")
    
    def get_history(self, user_id: str) -> List[dict]:
        """
        Ambil chat history untuk user tertentu.
        
        Args:
            user_id: ID user (dari Telegram)
        
        Returns:
            List of message dictionaries
        """
        return self.histories.get(str(user_id), [])
    
    def add_message(self, user_id: str, role: str, content: str):
        """
        Tambahkan pesan ke history user.
        
        Args:
            user_id: ID user
            role: 'user' atau 'assistant'
            content: Isi pesan
        """
        user_id = str(user_id)
        
        # Inisialisasi history jika belum ada
        if user_id not in self.histories:
            self.histories[user_id] = []
        
        # Tambahkan pesan
        self.histories[user_id].append({
            "role": role,
            "content": content
        })
        
        # Batasi panjang history
        if len(self.histories[user_id]) > MAX_HISTORY_LENGTH:
            # Hapus pesan paling lama (kecuali system prompt)
            self.histories[user_id] = self.histories[user_id][-MAX_HISTORY_LENGTH:]
        
        # Simpan ke file
        self._save_to_file()
    
    def clear_history(self, user_id: str):
        """
        Hapus semua chat history untuk user tertentu.
        
        Args:
            user_id: ID user
        """
        user_id = str(user_id)
        if user_id in self.histories:
            self.histories[user_id] = []
            self._save_to_file()
            print(f"[INFO] History cleared for user {user_id}")
    
    def add_exchange(self, user_id: str, user_message: str, ai_response: str):
        """
        Tambahkan satu pertukaran pesan (user + assistant).
        
        Args:
            user_id: ID user
            user_message: Pesan dari user
            ai_response: Respons dari AI
        """
        self.add_message(user_id, "user", user_message)
        self.add_message(user_id, "assistant", ai_response)


# Singleton instance
chat_memory = ChatMemory()
