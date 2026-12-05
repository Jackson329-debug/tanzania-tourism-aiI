import os
from datetime import datetime
import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(
    page_title="TANZANIA TOURISM AI",
    page_icon="🇹🇿",
    layout="wide",
)

# API Key yako
DEFAULT_API_KEY = "AQ.Ab8RN6LJf6ZPLCdSb-6sAlMQImvesc90v7D8GRdBeDK9NqhIcQ"
api_key = os.environ.get("GEMINI_API_KEY") or DEFAULT_API_KEY
if not api_key:
    try:
        if "GEMINI_API_KEY" in st.secrets:
            api_key = st.secrets["GEMINI_API_KEY"]
    except Exception:
        pass

client = genai.Client(api_key=api_key)

MAELEKEZO_YA_MFUMO = """
Wewe ni 'TANZANIA TOURISM AI', mtaalamu wa vivutio vya utalii vya Tanzania Bara na Zanzibar.
Saidia kuhusu mbuga za wanyama (Serengeti, Ngorongoro, Tarangire, Ruaha, Mikumi, Nyerere, Gombe, n.k.),
Mlima Kilimanjaro, Zanzibar (Stone Town, Nungwi, Kendwa, Jozani, Prison Island, Safari Blue, Spice Tours),
mikoa (Dar es Salaam, Dodoma, Arusha, Mwanza, Ziwa Victoria), ratiba, bajeti, na misimu.
Jibu kwa lugha anayotumia mtumiaji (Kiswahili au Kiingereza) kwa mpangilio mzuri na ulio wazi.
Kama swali halihusu utalii, jiografia, au utamaduni wa Tanzania/Zanzibar, mjibu kwa heshima kuwa unahusika na utalii wa Tanzania na Zanzibar pekee.
"""

UJUMBE_WA_KARIBU = (
    "Karibu kwenye **TANZANIA TOURISM AI**! Niulize chochote kuhusu vivutio vya "
    "**Tanzania Bara na Zanzibar** (hifadhi, fukwe, Kilimanjaro, ratiba, au bajeti) kwa Kiswahili au Kiingereza."
)

def tengeneza_chat(kichwa="Mazungumzo Mapya"):
    return {
        "title": kichwa,
        "time": datetime.now().strftime("%H:%M"),
        "messages": [{"role": "assistant", "content": UJUMBE_WA_KARIBU}],
    }

if "chats" not in st.session_state:
    st.session_state.chats = [tengeneza_chat("Karibu Tanzania & Zanzibar")]
if "current_idx" not in st.session_state:
    st.session_state.current_idx = 0
if "quick_prompt" not in st.session_state:
    st.session_state.quick_prompt = None

chat = st.session_state.chats[st.session_state.current_idx]

# Sidebar: New Chat, History, Popular Regions
with st.sidebar:
    st.title("🇹🇿 Tanzania Tourism AI")
    st.caption("Mwongozo wa Utalii Tanzania & Zanzibar")

    if st.button("＋ New Chat", use_container_width=True):
        st.session_state.chats.insert(0, tengeneza_chat())
        st.session_state.current_idx = 0
        st.session_state.quick_prompt = None
        st.rerun()

    st.subheader("🕒 Chat History")
    for i, item in enumerate(st.session_state.chats):
        alama = "▶ " if i == st.session_state.current_idx else "• "
        if st.button(f"{alama}{item['title']} ({item['time']})", key=f"c_{i}", use_container_width=True):
            st.session_state.current_idx = i
            st.session_state.quick_prompt = None
            st.rerun()

    if st.button("🗑️ Futa Historia", use_container_width=True):
        st.session_state.chats = [tengeneza_chat("Mazungumzo Mapya")]
        st.session_state.current_idx = 0
        st.rerun()

    st.subheader("🗺️ Popular Regions")
    maeneo = [
        ("🦁 Serengeti", "Nieleze kuhusu Hifadhi ya Serengeti na vivutio vyake."),
        ("🏖️ Zanzibar", "Vivutio vikuu vya Zanzibar ni vipi?"),
        ("🏔️ Kilimanjaro", "Nieleze kuhusu Mlima Kilimanjaro na upandaji wake."),
        ("🦒 Ngorongoro", "Kuna nini cha kipekee Ngorongoro?"),
        ("🏙️ Dar es Salaam", "Vivutio vya utalii Dar es Salaam ni vipi?"),
        ("🏛️ Dodoma", "Dodoma inajulikana kwa nini?"),
        ("🌊 Lake Victoria", "Nieleze kuhusu Ziwa Victoria na utalii wake."),
    ]
    for jina, swali in maeneo:
        if st.button(jina, key=f"m_{jina}", use_container_width=True):
            st.session_state.quick_prompt = swali

# Main area
st.header("🇹🇿 TANZANIA TOURISM AI")
st.info("Msaidizi wako wa vivutio vya utalii Tanzania Bara na Visiwa vya Zanzibar")

for msg in chat["messages"]:
    avatar = "🧑" if msg["role"] == "user" else "🦁"
    with st.chat_message(msg["role"], avatar=avatar):
        st.markdown(msg["content"])

typed = st.chat_input("Uliza kuhusu Serengeti, Zanzibar, Kilimanjaro...")
prompt = st.session_state.quick_prompt or typed
st.session_state.quick_prompt = None

if prompt:
    if sum(1 for m in chat["messages"] if m["role"] == "user") == 0:
        chat["title"] = (prompt[:28] + "...") if len(prompt) > 28 else prompt
        chat["time"] = datetime.now().strftime("%H:%M")

    chat["messages"].append({"role": "user", "content": prompt})
    with st.chat_message("user", avatar="🧑"):
        st.markdown(prompt)

    with st.chat_message("assistant", avatar="🦁"):
        box = st.empty()
        full_text = ""
        try:
            historia = "\n".join([f"{m['role']}: {m['content']}" for m in chat["messages"]])
            stream = client.models.generate_content_stream(
                model="gemini-3.5-flash-lite",
                contents=historia,
                config=types.GenerateContentConfig(
                    system_instruction=MAELEKEZO_YA_MFUMO,
                    temperature=0.7,
                ),
            )
            for chunk in stream:
                if chunk.text:
                    full_text += chunk.text
                    box.markdown(full_text + "▌")
            box.markdown(full_text)
        except Exception as e:
            full_text = f"Hitilafu ya API: {e}"
            box.error(full_text)

    chat["messages"].append({"role": "assistant", "content": full_text})
