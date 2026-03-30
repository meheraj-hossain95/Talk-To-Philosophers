import os, base64, yaml, html
import streamlit as st
from rag_pipeline import PhilosopherRAG

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
st.set_page_config(page_title="Talk To Philosophers", layout="centered")

def b64(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode()

def load_philosophers():
    out = {}
    for folder in sorted(os.listdir(os.path.join(BASE_DIR, "philosophers"))):
        cfg   = os.path.join(BASE_DIR, "philosophers", folder, "config.yaml")
        index = os.path.join(BASE_DIR, "indexes", folder, "index.faiss")
        if os.path.exists(cfg) and os.path.exists(index):
            out[yaml.safe_load(open(cfg))["philosopher"]["name"]] = folder
    return out

@st.cache_resource(show_spinner=False)
def load_rag(folder):
    os.chdir(BASE_DIR)
    return PhilosopherRAG(folder)

def get_avatar(folder):
    path = os.path.join(BASE_DIR, "philosophers", folder, "avatar.png")
    return path if os.path.exists(path) else None

bg = "linear-gradient(135deg, #f4f7f5 0%, #eef3f8 55%, #f6f8fb 100%)"

# ── Global Styles ──
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Playfair+Display:wght@400;600;700&family=Cormorant+Garamond:ital,wght@0,400;0,600;1,400&display=swap');

html, body, [data-testid="stAppViewContainer"], [data-testid="stApp"], .main {{
    background: {bg} center/cover no-repeat fixed !important;
    font-family: 'Crimson Pro', Georgia, serif;
}}
[data-testid="stHeader"], footer, #MainMenu, [data-testid="stToolbar"] {{ display: none !important; }}
.block-container {{ max-width: 1200px; padding: 0 2rem 5rem !important; margin: 0 auto; }}

/* Selection Page */
.sel-title {{ font-family: 'Playfair Display', serif; font-size: clamp(2rem, 3.2vw, 2.8rem); font-weight: 700; color: #1A0F0A; text-align: center; margin: 2.2rem 0 0.35rem; }}
.sel-sub {{ font-family: 'Inter', sans-serif; font-size: 0.96rem; color: #6B4423; text-align: center; margin-bottom: 1.8rem; }}
.philosopher-grid {{ margin-top: 0.5rem; }}
.philosopher-card {{
    display: block;
    text-decoration: none !important;
    text-align: center;
    padding: 0.65rem;
    border-radius: 12px;
    background: rgba(255, 248, 235, 0.55);
    border: 1px solid rgba(160, 110, 50, 0.35);
    transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
}}
.philosopher-card:hover {{
    transform: translateY(-3px);
    box-shadow: 0 10px 25px rgba(32, 17, 3, 0.25);
    border-color: rgba(218, 165, 32, 0.8);
}}
.philosopher-avatar {{
    width: 100%;
    max-width: 120px;
    aspect-ratio: 1/1;
    margin: 0 auto;
    border-radius: 10px;
    object-fit: cover;
    border: 1px solid rgba(160, 110, 50, 0.45);
    background: rgba(255, 255, 255, 0.35);
}}
.philosopher-placeholder {{
    width: 100%;
    max-width: 120px;
    aspect-ratio: 1/1;
    margin: 0 auto;
    border-radius: 10px;
    border: 1px dashed rgba(160, 110, 50, 0.45);
    background: rgba(255, 248, 235, 0.65);
    display: flex;
    align-items: center;
    justify-content: center;
    color: #6B4423;
    font-family: 'Inter', sans-serif;
    font-size: 0.9rem;
}}
.philosopher-name {{
    margin-top: 0.55rem;
    font-family: 'Cormorant Garamond', serif;
    font-size: 1.18rem;
    font-weight: 600;
    color: #24150A;
}}

/* Chat Bubbles */
.chat-row {{ display: flex; width: 100%; margin-bottom: .85rem; align-items: flex-end; gap: 8px; }}
.chat-row.bot {{ justify-content: flex-start; }}
.chat-row.user {{ justify-content: flex-end; }}
.msg-bot, .msg-user {{ max-width: 75%; padding: .7rem 1rem; border-radius: 14px; font-size: .96rem; line-height: 1.65; box-shadow: 0 1px 3px rgba(16, 24, 40, 0.08); }}
.msg-bot {{ background: rgba(255, 255, 255, 0.92); border: 1px solid rgba(208, 213, 221, 0.95); color: #101828; border-top-left-radius: 8px; }}
.msg-user {{ background: #0f766e; border: 1px solid #0d5f59; color: #ffffff; border-top-right-radius: 8px; }}
.avatar {{ width: 34px; height: 34px; border-radius: 50%; object-fit: cover; border: 1px solid rgba(208, 213, 221, 1); }}

/* Chat container - narrower */
.chat-container {{ max-width: 650px; margin: 0 auto; }}

/* Thinking Animation */
.msg-thinking {{ max-width: 75%; padding: .7rem 1rem; border-radius: 14px; background: rgba(255,255,255,.82); border: 1px dashed rgba(148, 163, 184, .9); color: #667085; font-style: italic; display: flex; align-items: center; gap: 8px; }}
.thinking-dots {{ display: inline-flex; gap: 4px; }}
.thinking-dots span {{ width: 6px; height: 6px; border-radius: 50%; background: rgba(71, 84, 103, .55); animation: bounce 1.2s infinite; }}
.thinking-dots span:nth-child(2) {{ animation-delay: .2s; }}
.thinking-dots span:nth-child(3) {{ animation-delay: .4s; }}
@keyframes bounce {{ 0%, 80%, 100% {{ transform: scale(0.7); opacity: .5; }} 40% {{ transform: scale(1); opacity: 1; }} }}

/* Input Bar - centered and narrower */
[data-testid="stBottom"] {{ max-width: 650px; margin: 0 auto; left: 0; right: 0; }}
[data-testid="stChatInput"] {{ background: rgba(255,255,255,.96) !important; border: 1px solid #d0d5dd !important; border-radius: 12px !important; box-shadow: 0 1px 3px rgba(16,24,40,.06); }}
[data-testid="stChatInput"]:focus-within {{ border-color: #5fb4ad !important; box-shadow: 0 0 0 3px rgba(15,118,110,.16); }}
[data-testid="stChatInput"] textarea {{ background: transparent !important; color: #000 !important; }}
[data-testid="stChatInput"] button {{ background: #0f766e !important; border: 1px solid #0d5f59 !important; border-radius: 9px !important; color: #fff !important; }}
[data-testid="stBottom"] > div {{ background: transparent !important; }}
</style>
""", unsafe_allow_html=True)

# ── State ──
for k, v in {"page": "select", "folder": None, "name": None, "messages": []}.items():
    if k not in st.session_state:
        st.session_state[k] = v

philosophers = load_philosophers()

def render_messages():
    folder = st.session_state.folder
    avatar_path = get_avatar(folder) if folder else None
    avatar_tag = f'<img src="data:image/png;base64,{b64(avatar_path)}" class="avatar"/>' if avatar_path else ""
    for m in st.session_state.messages:
        if m["role"] == "user":
            st.markdown(f'<div class="chat-row user"><div class="msg-user">{m["content"]}</div></div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="chat-row bot">{avatar_tag}<div class="msg-bot">{m["content"]}</div></div>', unsafe_allow_html=True)

# ── Selection Page ──
if st.session_state.page == "select":
    st.markdown('<div class="sel-title">Talk To Philosophers</div>', unsafe_allow_html=True)
    st.markdown('<div class="sel-sub">Select a thinker to begin a conversation</div>', unsafe_allow_html=True)
    if not philosophers:
        st.error("No indexed philosophers found.")
        st.stop()

    picked_folder = st.query_params.get("pick")
    if picked_folder and picked_folder in philosophers.values():
        selected_name = next(name for name, folder in philosophers.items() if folder == picked_folder)
        st.query_params.clear()
        st.session_state.update(page="chat", folder=picked_folder, name=selected_name, messages=[])
        st.rerun()

    items = sorted(philosophers.items(), key=lambda x: x[0])
    cards_per_row = 3
    st.markdown('<div class="philosopher-grid">', unsafe_allow_html=True)
    for i in range(0, len(items), cards_per_row):
        row_items = items[i:i + cards_per_row]
        cols = st.columns(cards_per_row)
        for col_idx, (name, folder) in enumerate(row_items):
            safe_name = html.escape(name)
            avatar_path = get_avatar(folder)
            if avatar_path:
                img_tag = f'<img class="philosopher-avatar" src="data:image/png;base64,{b64(avatar_path)}" alt="{safe_name}" />'
            else:
                img_tag = '<div class="philosopher-placeholder">No image</div>'
            with cols[col_idx]:
                st.markdown(
                    f'''<a class="philosopher-card" href="?pick={folder}" target="_self">
                            {img_tag}
                            <div class="philosopher-name">{safe_name}</div>
                        </a>''',
                    unsafe_allow_html=True,
                )
    st.markdown('</div>', unsafe_allow_html=True)

# ── Chat Page ──
else:
    name = st.session_state.name

    # Check for new_chat query param
    if st.query_params.get("action") == "new_chat":
        st.query_params.clear()
        load_rag.clear()
        st.session_state.update(page="select", folder=None, name=None, messages=[])
        st.cache_resource.clear()                    # clears everything cached
        st.rerun()

    # Navbar styles
    st.markdown('''
    <style>
    .navbar-row {
        background: rgba(255, 255, 255, 0.96);
        border: 1px solid #d0d5dd;
        border-radius: 12px;
        box-shadow: 0 2px 8px rgba(16, 24, 40, 0.08);
        margin: -1rem -2rem 1.5rem -2rem;
        padding: 0.8rem 1.2rem;
        display: flex;
        align-items: center;
        justify-content: space-between;
    }
    .nav-brand {
        font-family: 'Inter', sans-serif;
        font-size: 1rem;
        font-weight: 700;
        color: #111827;
    }
    .nav-philosopher {
        font-family: 'Inter', sans-serif;
        font-size: 0.95rem;
        font-weight: 600;
        color: #344054;
    }
    .nav-btn {
        background: #ffffff;
        border: 1px solid #d0d5dd;
        border-radius: 8px;
        color: #344054 !important;
        font-size: 0.8rem;
        font-weight: 600;
        padding: 0.45rem 0.8rem;
        font-family: 'Inter', sans-serif;
        cursor: pointer;
        text-decoration: none;
        transition: all 0.2s;
    }
    .nav-btn:hover {
        background: #f9fafb;
        border-color: #98a2b3;
    }
    .nav-btn, .nav-btn:hover, .nav-btn:visited, .nav-btn:active, .nav-btn:focus {
        text-decoration: none !important;
    }
    </style>
    ''', unsafe_allow_html=True)

    # Navbar with button as link
    st.markdown(f'''
    <div class="navbar-row">
        <span class="nav-brand">Talk To Philosophers</span>
        <span class="nav-philosopher">{name}</span>
        <a href="?action=new_chat" class="nav-btn" target="_self">New Chat</a>
    </div>
    ''', unsafe_allow_html=True)

    # Chat messages in centered container
    _, chat_col, _ = st.columns([1, 4, 1])
    with chat_col:
        render_messages()

    q = st.chat_input(f"Ask {name}...")
    if q:
        avatar_path = get_avatar(st.session_state.folder)
        avatar_tag = f'<img src="data:image/png;base64,{b64(avatar_path)}" class="avatar"/>' if avatar_path else ""
        st.session_state.messages.append({"role": "user", "content": q})

        # Render new messages in centered container to match layout
        _, msg_col, _ = st.columns([1, 4, 1])
        with msg_col:
            st.markdown(f'<div class="chat-row user"><div class="msg-user">{q}</div></div>', unsafe_allow_html=True)

            thinking_slot = st.empty()
            thinking_slot.markdown(f'<div class="chat-row bot">{avatar_tag}<div class="msg-thinking"><div class="thinking-dots"><span></span><span></span><span></span></div>Thinking...</div></div>', unsafe_allow_html=True)

            ans = load_rag(st.session_state.folder).ask(q)
            thinking_slot.markdown(f'<div class="chat-row bot">{avatar_tag}<div class="msg-bot">{ans}</div></div>', unsafe_allow_html=True)

        st.session_state.messages.append({"role": "ai", "content": ans})
        st.rerun()
