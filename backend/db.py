import os
from dotenv import load_dotenv
from supabase import create_client, Client

load_dotenv()

# Admin client: full database access. Only ever used inside the backend.
supabase: Client = create_client(os.environ["SUPABASE_URL"], os.environ["SUPABASE_KEY"])


def auth_client() -> Client:
    """A fresh, low-privilege client for each sign-in step,
    so a user's session never gets mixed into the admin client."""
    return create_client(os.environ["SUPABASE_URL"], os.environ["SUPABASE_PUBLISHABLE_KEY"])