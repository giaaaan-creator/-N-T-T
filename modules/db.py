import streamlit as st
from supabase import create_client
from datetime import datetime, timezone
from uuid import uuid4

_client = None

def get_db():
    global _client
    if _client is None:
        url = st.secrets["supabase_url"]
        key = st.secrets["supabase_service_role_key"]
        _client = create_client(url, key)
    return _client

def get_events():
    response = get_db().table("events").select("*").order("opens_at").execute()
    return response.data or []

def create_tree(name, tree_type, event_id):
    slug = uuid4().hex[:10]
    owner_token = __import__("secrets").token_urlsafe(24)
    # The caller passes a hash placeholder; replace with the hash of the generated token.
    from modules.security import hash_token
    payload = {
        "name": name,
        "tree_type": tree_type,
        "event_id": event_id,
        "slug": slug,
        "owner_token_hash": hash_token(owner_token),
        "is_active": True,
    }
    response = get_db().table("trees").insert(payload).execute()
    if not response.data:
        raise RuntimeError("Database không trả về cây vừa tạo.")
    return {"slug": slug, "owner_token": owner_token, "tree": response.data[0]}

def get_tree_by_slug(slug):
    response = get_db().table("trees").select("*").eq("slug", slug).eq("is_active", True).limit(1).execute()
    return response.data[0] if response.data else None

def get_wishes(tree_id, approved_only=True, pending_only=False):
    query = get_db().table("wishes").select("*").eq("tree_id", tree_id)
    if approved_only:
        query = query.eq("approved", True)
    if pending_only:
        query = query.eq("approved", False)
    response = query.order("created_at", desc=True).limit(200).execute()
    return response.data or []

def create_wish(tree_id, sender_name, message, is_anonymous, ornament_type):
    payload = {
        "tree_id": tree_id,
        "sender_name": sender_name,
        "message": message,
        "is_anonymous": is_anonymous,
        "ornament_type": ornament_type,
        "approved": False,
    }
    response = get_db().table("wishes").insert(payload).execute()
    if not response.data:
        raise RuntimeError("Không lưu được lời chúc.")
    return response.data[0]

def moderate_wish(wish_id, approved):
    get_db().table("wishes").update({"approved": approved}).eq("id", wish_id).execute()

def update_event(event_id, enabled, opens_at, closes_at):
    get_db().table("events").update({
        "enabled": enabled,
        "opens_at": opens_at,
        "closes_at": closes_at,
    }).eq("id", event_id).execute()

def list_recent_trees():
    return get_db().table("trees").select("name,tree_type,slug,is_active,created_at").order("created_at", desc=True).limit(30).execute().data or []

def list_recent_wishes():
    return get_db().table("wishes").select("id,sender_name,message,approved,created_at").eq("approved", False).order("created_at", desc=True).limit(50).execute().data or []

def get_stats():
    trees = get_db().table("trees").select("id", count="exact").execute().count or 0
    wishes = get_db().table("wishes").select("id", count="exact").execute().count or 0
    pending = get_db().table("wishes").select("id", count="exact").eq("approved", False).execute().count or 0
    return {"trees": trees, "wishes": wishes, "pending": pending}
