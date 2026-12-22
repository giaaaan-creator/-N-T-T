import streamlit as st
from datetime import datetime
from zoneinfo import ZoneInfo

from modules.db import get_db, get_events, get_tree_by_slug, create_tree, get_wishes, create_wish
from modules.security import verify_token, clean_text
from modules.ui import render_tree, render_event_card, inject_css, make_qr

TZ = ZoneInfo("Asia/Ho_Chi_Minh")

st.set_page_config(
    page_title="Tết Của Chúng Ta",
    page_icon="🌸",
    layout="wide",
    initial_sidebar_state="collapsed",
)
inject_css()

def now_vn():
    return datetime.now(TZ)

def event_status(event):
    now = now_vn()
    opens = datetime.fromisoformat(event["opens_at"].replace("Z", "+00:00")).astimezone(TZ)
    closes = datetime.fromisoformat(event["closes_at"].replace("Z", "+00:00")).astimezone(TZ)
    if not event.get("enabled", True):
        return "disabled", opens, closes
    if now < opens:
        return "upcoming", opens, closes
    if now > closes:
        return "closed", opens, closes
    return "open", opens, closes

def fmt_dt(dt):
    return dt.strftime("%H:%M ngày %d/%m/%Y")

def go_to_tree(slug):
    st.query_params["tree"] = slug
    st.rerun()

def render_header():
    st.markdown(
        """
        <div class="hero">
          <div class="hero-kicker">🌼 TẾT VIỆT NAM · KẾT NỐI YÊU THƯƠNG</div>
          <h1>Tết Của Chúng Ta</h1>
          <p>Mỗi lời chúc là một món quà, mỗi người góp một sắc xuân.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

def render_home(events):
    render_header()
    st.markdown("### 🌸 Chọn mùa Tết")
    if not events:
        st.warning("Chưa có sự kiện nào. Quản trị viên cần tạo dữ liệu sự kiện trong Supabase.")
    cols = st.columns(2)
    for i, event in enumerate(events[:2]):
        with cols[i]:
            render_event_card(event, event_status(event))
            if st.button("🌿 Tạo cây cho sự kiện này", key=f"create_{event['id']}", use_container_width=True):
                st.session_state["selected_event"] = event["id"]
                st.session_state["nav_page"] = "Tạo cây"
                st.rerun()
    st.markdown("---")
    st.markdown(
        """
        <div class="info-panel">
          <b>Cách tham gia</b><br>
          1. Tạo cây mai hoặc cây đào của riêng bạn.<br>
          2. Chia sẻ đường dẫn cây cho bạn bè và người thân.<br>
          3. Đến thời điểm khai hội, mọi người có thể gửi lời chúc và treo vật phẩm lên cây.
        </div>
        """,
        unsafe_allow_html=True,
    )

def render_create(events):
    st.markdown("## 🌳 Tạo cây Tết của bạn")
    if not events:
        st.error("Chưa có sự kiện để tạo cây.")
        return
    event_ids = [e["id"] for e in events]
    event_map = {e["id"]: e for e in events}
    default_id = st.session_state.get("selected_event", event_ids[0])
    if default_id not in event_ids:
        default_id = event_ids[0]
    selected = st.selectbox(
        "Chọn mùa Tết",
        event_ids,
        index=event_ids.index(default_id),
        format_func=lambda x: event_map[x]["name"],
    )
    tree_type = st.radio("Chọn loại cây", ["mai", "dao"], horizontal=True,
                         format_func=lambda x: "🌼 Cây mai" if x == "mai" else "🌸 Cây đào")
    tree_name = st.text_input("Đặt tên cho cây", placeholder="Ví dụ: Cây Tết của Gia An", max_chars=60)
    st.caption("Bạn có thể tạo cây trước khai hội. Chức năng gửi lời chúc sẽ tự mở theo lịch sự kiện.")
    if st.button("✨ Tạo cây của tôi", type="primary", use_container_width=True):
        if not tree_name.strip():
            st.error("Bạn hãy nhập tên cho cây.")
            return
        try:
            result = create_tree(
                name=clean_text(tree_name, 60),
                tree_type=tree_type,
                event_id=selected,
            )
            # create_tree returns slug and the raw owner token for one-time display
            st.session_state["new_tree_result"] = result
            st.success("Tạo cây thành công!")
            st.rerun()
        except Exception as exc:
            st.error(f"Chưa tạo được cây: {exc}")

    result = st.session_state.get("new_tree_result")
    if result:
        st.success("Cây của bạn đã sẵn sàng. Hãy lưu mã quản lý ngay, mã này chỉ hiển thị một lần.")
        st.code(result["owner_token"], language="text")
        st.warning("Không chia sẻ mã quản lý này. Ai có mã đều có thể quản lý cây của bạn.")
        base = st.secrets.get("public_base_url", "").rstrip("/")
        link = f"{base}/?tree={result['slug']}" if base else f"?tree={result['slug']}"
        st.markdown("**Đường dẫn chia sẻ cây:**")
        st.code(link)
        qr = make_qr(link)
        if qr:
            st.image(qr, caption="Mã QR mở cây của bạn", width=220)
        if st.button("Mở cây vừa tạo", type="primary"):
            st.session_state.pop("new_tree_result", None)
            go_to_tree(result["slug"])

def render_tree_page(slug, events):
    tree = get_tree_by_slug(slug)
    if not tree:
        st.error("Không tìm thấy cây này. Có thể đường dẫn chưa đúng hoặc cây đã bị khóa.")
        return
    event = next((e for e in events if e["id"] == tree["event_id"]), None)
    status = event_status(event) if event else ("disabled", None, None)
    st.markdown(f"## 🌸 {tree['name']}")
    st.caption(f"{'Cây mai' if tree['tree_type'] == 'mai' else 'Cây đào'} · {event['name'] if event else 'Sự kiện'}")
    wishes = get_wishes(tree["id"], approved_only=True)
    render_tree(tree["tree_type"], wishes)
    st.markdown(f"<div class='wish-count'>💌 {len(wishes)} lời chúc đã được gửi đến cây này</div>", unsafe_allow_html=True)

    if status[0] == "upcoming":
        st.info(f"🌱 Cây đã sẵn sàng! Chức năng gửi lời chúc sẽ mở lúc {fmt_dt(status[1])} (giờ Việt Nam).")
    elif status[0] == "closed":
        st.info("🌼 Sự kiện đã khép lại. Bạn vẫn có thể xem lại cây và những lời chúc.")
    elif status[0] == "disabled":
        st.warning("Sự kiện hiện đang tạm khóa.")
    else:
        st.markdown("### 💌 Gửi lời chúc")
        with st.form("wish_form", clear_on_submit=True):
            sender = st.text_input("Tên người gửi", placeholder="Tên hoặc biệt danh", max_chars=40)
            anonymous = st.checkbox("Gửi lời chúc ẩn danh")
            message = st.text_area("Lời chúc", placeholder="Viết lời chúc chân thành của bạn...", max_chars=500, height=110)
            ornament = st.selectbox(
                "Chọn vật phẩm trang trí",
                ["red_envelope", "greeting_card", "lantern", "gold_coin", "firework"],
                format_func=lambda x: {
                    "red_envelope": "🧧 Bao lì xì",
                    "greeting_card": "💌 Thiệp chúc Tết",
                    "lantern": "🏮 Đèn lồng",
                    "gold_coin": "🪙 Đồng tiền vàng",
                    "firework": "🎆 Pháo hoa",
                }[x],
            )
            submitted = st.form_submit_button("🌸 Gửi lời chúc", type="primary", use_container_width=True)
        if submitted:
            if not message.strip():
                st.error("Bạn hãy nhập nội dung lời chúc.")
            else:
                try:
                    create_wish(
                        tree_id=tree["id"],
                        sender_name="Ẩn danh" if anonymous else (clean_text(sender, 40) or "Một người bạn"),
                        message=clean_text(message, 500),
                        is_anonymous=anonymous,
                        ornament_type=ornament,
                    )
                    st.success("Lời chúc đã được gửi đến cây! 🌸")
                    st.rerun()
                except Exception as exc:
                    st.error(f"Chưa gửi được lời chúc: {exc}")

    with st.expander("💌 Xem những lời chúc"):
        if wishes:
            for wish in wishes:
                icon = {
                    "red_envelope": "🧧", "greeting_card": "💌", "lantern": "🏮",
                    "gold_coin": "🪙", "firework": "🎆"
                }.get(wish["ornament_type"], "🌸")
                st.markdown(
                    f"<div class='wish-card'><div>{icon} <b>{wish['sender_name']}</b></div><div>{wish['message']}</div></div>",
                    unsafe_allow_html=True,
                )
        else:
            st.caption("Cây chưa có lời chúc nào. Hãy chia sẻ cây để nhận những món quà đầu tiên!")

    with st.expander("🔐 Quản lý cây của tôi"):
        token = st.text_input("Nhập mã quản lý cây", type="password", key=f"owner_{slug}")
        if token:
            if verify_token(token, tree["owner_token_hash"]):
                st.success("Xác thực thành công. Bạn có thể xem lời chúc đang chờ duyệt.")
                pending = get_wishes(tree["id"], approved_only=False, pending_only=True)
                if not pending:
                    st.caption("Không có lời chúc chờ duyệt.")
                else:
                    for wish in pending:
                        st.write(f"**{wish['sender_name']}**: {wish['message']}")
                        c1, c2 = st.columns(2)
                        if c1.button("Duyệt", key=f"approve_{wish['id']}"):
                            from modules.db import moderate_wish
                            moderate_wish(wish["id"], True)
                            st.rerun()
                        if c2.button("Ẩn", key=f"hide_{wish['id']}"):
                            from modules.db import moderate_wish
                            moderate_wish(wish["id"], False)
                            st.rerun()
            else:
                st.error("Mã quản lý không chính xác.")

def render_admin(events):
    st.markdown("## 🛠️ Quản trị")
    password = st.text_input("Mật khẩu quản trị", type="password")
    admin_password = st.secrets.get("admin_password", "")
    if not admin_password:
        st.warning("Chưa cấu hình admin_password trong Streamlit Secrets.")
        return
    if password != admin_password:
        st.info("Nhập mật khẩu quản trị để tiếp tục.")
        return
    st.success("Đã đăng nhập quản trị.")
    from modules.db import update_event, list_recent_trees, list_recent_wishes, moderate_wish, get_stats
    stats = get_stats()
    c1, c2, c3 = st.columns(3)
    c1.metric("Tổng số cây", stats["trees"])
    c2.metric("Tổng lời chúc", stats["wishes"])
    c3.metric("Lời chúc chờ duyệt", stats["pending"])
    st.markdown("### 🗓️ Cài đặt khai hội")
    for event in events:
        with st.expander(event["name"], expanded=False):
            open_dt = datetime.fromisoformat(event["opens_at"].replace("Z", "+00:00")).astimezone(TZ)
            close_dt = datetime.fromisoformat(event["closes_at"].replace("Z", "+00:00")).astimezone(TZ)
            with st.form(f"event_{event['id']}"):
                enabled = st.checkbox("Bật sự kiện", value=event.get("enabled", True))
                open_date = st.date_input("Ngày mở", value=open_dt.date(), key=f"open_date_{event['id']}")
                open_time = st.time_input("Giờ mở", value=open_dt.time().replace(tzinfo=None), key=f"open_time_{event['id']}")
                close_date = st.date_input("Ngày đóng", value=close_dt.date(), key=f"close_date_{event['id']}")
                close_time = st.time_input("Giờ đóng", value=close_dt.time().replace(tzinfo=None), key=f"close_time_{event['id']}")
                if st.form_submit_button("Lưu cài đặt"):
                    new_open = datetime.combine(open_date, open_time).replace(tzinfo=TZ)
                    new_close = datetime.combine(close_date, close_time).replace(tzinfo=TZ)
                    if new_close <= new_open:
                        st.error("Thời điểm đóng phải sau thời điểm mở.")
                    else:
                        update_event(event["id"], enabled, new_open.isoformat(), new_close.isoformat())
                    st.success("Đã cập nhật sự kiện.")
                    st.rerun()
    st.markdown("### 🌳 Cây mới tạo")
    for tree in list_recent_trees():
        st.write(f"**{tree['name']}** · {tree['tree_type']} · {tree['slug']} · {'Đang hoạt động' if tree['is_active'] else 'Đã khóa'}")
    st.markdown("### 💌 Kiểm duyệt lời chúc")
    for wish in list_recent_wishes():
        st.markdown(f"**{wish['sender_name']}**: {wish['message']}")
        a, b = st.columns(2)
        if a.button("Duyệt", key=f"admin_approve_{wish['id']}"):
            moderate_wish(wish["id"], True)
            st.rerun()
        if b.button("Ẩn", key=f"admin_hide_{wish['id']}"):
            moderate_wish(wish["id"], False)
            st.rerun()

def main():
    try:
        get_db()
        events = get_events()
    except Exception as exc:
        st.error("Chưa kết nối được Supabase. Hãy cấu hình Secrets và chạy file supabase_schema.sql.")
        st.code(str(exc))
        st.stop()

    slug = st.query_params.get("tree")
    if slug:
        render_tree_page(slug, events)
        st.markdown("---")
        if st.button("← Về trang chủ"):
            st.query_params.clear()
            st.rerun()
        return

    page = st.radio("Điều hướng", ["Trang chủ", "Tạo cây", "Quản trị"], horizontal=True,
                    label_visibility="collapsed", key="nav_page")
    if page == "Trang chủ":
        render_home(events)
    elif page == "Tạo cây":
        render_create(events)
    else:
        render_admin(events)

if __name__ == "__main__":
    main()
