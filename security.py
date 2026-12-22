import hashlib
import re
import secrets
import html

def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()

def verify_token(token: str, token_hash: str) -> bool:
    return secrets.compare_digest(hash_token(token), token_hash or "")

def make_slug() -> str:
    return secrets.token_urlsafe(8).replace("-", "").replace("_", "")[:10].lower()

def clean_text(value: str, max_length: int) -> str:
    value = html.escape((value or "").strip())
    value = re.sub(r"\s+", " ", value)
    return value[:max_length]
