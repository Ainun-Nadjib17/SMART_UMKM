import os
from dotenv import load_dotenv
from supabase import create_client, Client

# Baca kredensial dari .env (tidak pernah di-hardcode)
load_dotenv()

_client = None


def get_supabase():
    """Kembalikan Supabase client, atau None jika kredensial belum diatur."""
    global _client
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_KEY")
    if not url or not key:
        return None
    if _client is None:
        _client = create_client(url, key)
    return _client
