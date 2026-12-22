import streamlit as st
import streamlit.components.v1 as components
from datetime import datetime
from zoneinfo import ZoneInfo
from io import BytesIO
import qrcode
import html
import random

TZ = ZoneInfo("Asia/Ho_Chi_Minh")

def inject_css():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700;800&display=swap');
    html, body, [class*="css"] {font-family:'Be Vietnam Pro',sans-serif;}
    .stApp {background:linear-gradient(180deg,#fffaf0 0%,#fff5e9 48%,#fffaf4 100%);}
    .block-container {max-width:1050px;padding-top:1.3rem;padding-bottom:3rem;}
    .hero {text-align:center;padding:2.3rem 1.2rem 2rem;border-radius:26px;
      background:radial-gradient(circle at 50% 0%,#ffe7a7 0%,#b52e32 48%,#551c2b 100%);
      color:white;box-shadow:0 14px 38px rgba(100,30,30,.16);margin-bottom:1.5rem;}
    .hero-kicker {font-size:.75rem;letter-spacing:.18em;font-weight:700;color:#ffe9ae;}
    .hero h1 {font-size:clamp(2.1rem,6vw,4.1rem);line-height:1.1;margin:.7rem 0;font-weight:800;color:#fff9e9;}
    .hero p {font-size:1rem;color:#ffe8d4;margin:0;}
    .info-panel {background:#fff;border:1px solid #f1dfc9;border-radius:18px;padding:1.2rem;line-height:2;color:#633a2d;}
    .wish-count {text-align:center;padding:.8rem;color:#9c3b37;font-weight:700;}
    .wish-card {background:#fff;border:1px solid #f1dfc9;border-radius:14px;padding:12px 14px;margin:8px 0;color:#57352c;line-height:1.6;}
    div[data-testid="stMetric"] {background:#fff;border:1px solid #f1dfc9;padding:12px;border-radius:14px;}
    div.stButton>button[kind="primary"] {background:#b52e32;border-color:#b52e32;color:white;border-radius:12px;font-weight:700;}
    div.stButton>button {border-radius:12px;}
    [data-testid="stRadio"] > div {gap:12px;}
    </style>
    """, unsafe_allow_html=True)

def render_event_card(event, status):
    label, opens, closes = status
    colors = {"upcoming": "#a86b16", "open": "#287a50", "closed": "#777", "disabled": "#a33"}
    text = {
        "upcoming": f"Còn {(opens - datetime.now(TZ)).days} ngày · Mở lúc {opens.strftime('%H:%M %d/%m/%Y')} (giờ Việt Nam)",
        "open": "🌸 Đang khai hội – có thể gửi lời chúc!",
        "closed": "Sự kiện đã khép lại",
        "disabled": "Sự kiện đang tạm khóa",
    }[label]
    icon = "🎆" if "Dương" in event["name"] else "🌼"
    st.markdown(
        f"""<div style="background:#fff;border:1px solid #f0ddc7;border-radius:18px;padding:18px 18px 16px;min-height:145px">
        <div style="font-size:2rem">{icon}</div>
        <div style="font-size:1.15rem;font-weight:800;color:#6b302b">{html.escape(event['name'])}</div>
        <div style="font-size:.86rem;color:{colors[label]};margin-top:8px;font-weight:600">{text}</div>
        </div>""",
        unsafe_allow_html=True,
    )

def make_qr(value):
    try:
        qr = qrcode.QRCode(box_size=6, border=2)
        qr.add_data(value)
        qr.make(fit=True)
        img = qr.make_image(fill_color="#6b2929", back_color="white")
        buf = BytesIO()
        img.save(buf, format="PNG")
        return buf.getvalue()
    except Exception:
        return None

def render_tree(tree_type, wishes):
    blossoms = []
    rng = random.Random(42 if tree_type == "mai" else 43)
    flower = "#ffd34e" if tree_type == "mai" else "#f28aa9"
    for _ in range(70):
        x = rng.randint(20, 380)
        y = rng.randint(35, 330)
        # keep blossoms roughly within a tree-shaped silhouette
        width = max(28, 180 - abs(y - 190) * .55)
        if abs(x - 200) < width:
            blossoms.append(f'<circle cx="{x}" cy="{y}" r="{rng.randint(3,6)}" fill="{flower}" opacity=".95"/>')
    ornaments = []
    emoji = {
        "red_envelope":"🧧", "greeting_card":"💌", "lantern":"🏮",
        "gold_coin":"🪙", "firework":"🎆"
    }
    for i, wish in enumerate(wishes[:35]):
        x = 85 + (i * 67) % 230
        y = 95 + (i * 43) % 190
        ornaments.append(f'<div class="orn" style="left:{x/4}%;top:{y/4}%">{emoji.get(wish["ornament_type"],"🌸")}</div>')
    flower_label = "HOA MAI" if tree_type == "mai" else "HOA ĐÀO"
    svg = f"""
    <svg viewBox="0 0 400 370" role="img" aria-label="{flower_label}">
      <defs>
        <linearGradient id="trunk" x1="0" x2="1"><stop stop-color="#5a2b20"/><stop offset="1" stop-color="#9a5830"/></linearGradient>
      </defs>
      <ellipse cx="200" cy="345" rx="150" ry="17" fill="#e9c58b" opacity=".45"/>
      <path d="M198 342 C190 280 205 230 188 185 C165 155 130 155 104 118 M195 265 C225 225 253 207 291 184 M191 215 C164 190 158 160 161 128 M202 292 C245 275 278 250 308 222"
        fill="none" stroke="url(#trunk)" stroke-width="13" stroke-linecap="round"/>
      <path d="M198 342 C190 280 205 230 188 185 C165 155 130 155 104 118 M195 265 C225 225 253 207 291 184 M191 215 C164 190 158 160 161 128 M202 292 C245 275 278 250 308 222"
        fill="none" stroke="#c17b43" stroke-width="3" stroke-linecap="round" opacity=".5"/>
      {''.join(blossoms)}
    </svg>
    """
    title = "Cây mai ngày xuân" if tree_type == "mai" else "Cây đào ngày xuân"
    page = f"""
    <html><head><meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
    body{{margin:0;background:linear-gradient(160deg,#102d45,#1b4760 55%,#6e3b43);font-family:Arial,sans-serif}}
    .scene{{position:relative;overflow:hidden;min-height:470px;border-radius:22px;background:
      radial-gradient(circle at 50% 30%,rgba(255,220,140,.20),transparent 40%),
      linear-gradient(180deg,#102c46,#1b4961 65%,#8a5550);}}
    .stars{{position:absolute;inset:0;background-image:radial-gradient(#fff 1px,transparent 1.5px);background-size:37px 41px;opacity:.5}}
    .tree{{position:absolute;width:min(92%,440px);height:auto;left:50%;top:30px;transform:translateX(-50%);filter:drop-shadow(0 8px 12px #081a2a)}}
    .orn{{position:absolute;font-size:clamp(22px,5vw,34px);filter:drop-shadow(0 3px 4px #17212b);animation:sway 3s ease-in-out infinite alternate}}
    .ground{{position:absolute;bottom:28px;left:10%;right:10%;height:30px;border-radius:50%;background:rgba(245,215,157,.22);}}
    .caption{{position:absolute;bottom:12px;width:100%;text-align:center;color:#ffe8b2;font-weight:bold;letter-spacing:.12em;font-size:12px}}
    @keyframes sway{{from{{transform:rotate(-7deg) translateY(0)}}to{{transform:rotate(7deg) translateY(-5px)}}}}
    </style></head><body><div class="scene"><div class="stars"></div>
    <div class="tree">{svg}</div>{''.join(ornaments)}<div class="ground"></div><div class="caption">{title.upper()}</div></div></body></html>
    """
    components.html(page, height=480, scrolling=False)
