# app/main.py — NEXUS SHIELD v3.0 — МОДНИЙ ТЕМНИЙ ДИЗАЙН
import streamlit as st
import sys
from pathlib import Path
import streamlit as st

st.markdown("""
<style>
    /* Повне прибирання верхньої панелі та відступів */
    .css-1d391kg { padding-top: 0rem !important; }
    .block-container { padding-top: 0rem !important; }
    .css-18e3th9 { padding-top: 0rem !important; padding-bottom: 0rem !important; }
    header { visibility: hidden !important; }
    #MainMenu { visibility: hidden !important; }
    footer { visibility: hidden !important; }
</style>
""", unsafe_allow_html=True) 

sys.path.append(str(Path(__file__).parent.parent))

# ГЛОБАЛЬНИЙ ПРЕМІУМ ФОН
st.markdown("""
<style>
    .stApp {
        background: linear-gradient(135deg, #0a0e17 0%, #121826 50%, #1a2332 100%);
        background-attachment: fixed;
        color: #ffffff !important;
    }
    .css-1d391kg, .css-1v0mbdj, .block-container {
        background: transparent !important;
        padding-top: 2rem !important;
    }
    h1, h2, h3, h4, h5, h6 { color: #00ffff !important; text-shadow: 0 0 10px #00ffff30; }
    p, div, span, label { color: #e0e1ff !important; }
    .stButton>button {
        background: linear-gradient(145deg, #1e2a44, #0f1629) !important;
        color: #00ffff !important;
        border: 1.5px solid #00ffff !important;
        border-radius: 12px !important;
        padding: 12px 20px !important;
        font-weight: bold !important;
        transition: all 0.4s !important;
    }
    .stButton>button:hover {
        background: #00ffff !important;
        color: black !important;
        transform: translateY(-3px) !important;
        box-shadow: 0 10px 30px rgba(0, 255, 255, 0.4) !important;
    }
</style>
""", unsafe_allow_html=True)

st.set_page_config(
    page_title="NEXUS SHIELD v3.0",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded"
)

# === САЙДБАР — ГЛИБОКИЙ СИНІЙ ФОН + МОДНІ КНОПКИ ===
with st.sidebar:
    # Стиль для всього сайдбару — глибокий синій фон
    st.markdown("""
    <style>
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #0f172a 0%, #1e293b 50%, #334155 100%);
            border-right: 2px solid #00ffff33;
            box-shadow: 0 0 30px rgba(0, 255, 255, 0.15);
        }
        [data-testid="stSidebar"] .css-1d391kg {
            background: transparent !important;
        }
    </style>
    """, unsafe_allow_html=True)

    # Логотип — тепер на синьому фоні
    st.markdown("""
        <div style="text-align: center; padding: 30px; background: linear-gradient(135deg, #1e293b, #334155); 
                    border-radius: 20px; border: 2px solid #00ffff; box-shadow: 0 0 30px #00ffff30; margin-bottom: 30px;">
            <h1 style="color: #00ffff; margin:0; font-size: 32px; text-shadow: 0 0 20px #00ffff;">NEXUS<br>SHIELD</h1>
            <p style="color: #94a3b8; margin: 10px 0 0; font-size: 14px;">v3.0 • Intelligence Platform</p>
        </div>
    """, unsafe_allow_html=True)

    # Кнопки — залишаються неонові, але на синьому фоні виглядають ідеально
    pages = {
        "Dashboard": "dashboard",
        "World Map": "world_map",
        "Ukraine Intel": "ukraine_intel",
        "Data Explorer": "data_explorer",
        "Risk Calculator": "risk_calculator",
        "Cluster Analysis": "cluster_analysis",
        "Comparison Matrix": "comparison_matrix"
    }

    if 'current_page' not in st.session_state:
        st.session_state.current_page = "Dashboard"

    for display_name, module_name in pages.items():
        is_active = st.session_state.current_page == display_name
        btn_color = "#00ffff" if is_active else "#00ffff"
        bg_color = "linear-gradient(145deg, #1e293b, #334155)" if not is_active else "#00ffff"
        text_color = "black" if is_active else "#00ffff"

        if st.button(display_name, key=display_name, use_container_width=True):
            st.session_state.current_page = display_name
            st.rerun()

        # Додаємо підсвітку активної кнопки (якщо потрібно ще яскравіше)
        if is_active:
            st.markdown(f"""
            <style>
                button[kind="primary"][data-testid="stButton"][aria-pressed="true"] {{
                    background: #00ffff !important;
                    color: black !important;
                    font-weight: bold !important;
                }}
            </style>
            """, unsafe_allow_html=True)

# ЗАВАНТАЖЕННЯ СТОРІНОК
def load_page(module_name: str):
    try:
        module = __import__(f"app.ui.pages.{module_name}", fromlist=["show"])
        return module.show
    except Exception as err:  # ← ЗМІНИВ 'e' на 'err'
        def error_page():
            st.error("Сторінка тимчасово недоступна")
            st.code(f"Помилка: {err}")
            st.info(f"Створіть файл: app/ui/pages/{module_name}.py з функцією `def show():`")
        return error_page

page_map = {name: load_page(module) for name, module in pages.items()}

# ВИКОНАННЯ
current = st.session_state.current_page
page_map[current]()