# app/ui/pages/dashboard.py — ПРЕМІУМ ДАШБОРД
import streamlit as st

def show():
    st.markdown("""
        <div style="text-align: center; padding: 60px 20px; background: linear-gradient(135deg, rgba(0,255,255,0.1), rgba(10,14,23,0.9)); 
                    border-radius: 30px; border: 2px solid #00ffff; box-shadow: 0 0 50px rgba(0,255,255,0.3); margin: 30px 10px;">
            <h1 style="color: #00ffff; font-size: 60px; margin:0; text-shadow: 0 0 30px #00ffff;">
                NEXUS SHIELD
            </h1>
            <p style="font-size: 28px; color: #e0e1ff; margin: 20px 0;">Глобальний центр стратегічної розвідки</p>
            <p style="font-size: 18px; color: #94a3b8;">Версія 3.0 • Україна • 2025</p>
        </div>
    """, unsafe_allow_html=True)

    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.image("https://img.icons8.com/fluency/96/00ffff/shield.png", width=80)
        st.markdown("<p style='text-align:center; font-size:20px; color:#00ffff; margin:10px 0 5px;'>Країн</p>", unsafe_allow_html=True)
        st.markdown("<p style='text-align:center; font-size:32px; color:white; font-weight:bold;'>195+</p>", unsafe_allow_html=True)
    
    with col2:
        st.image("https://img.icons8.com/fluency/96/00ffff/globe-earth.png", width=80)
        st.markdown("<p style='text-align:center; font-size:20px; color:#00ffff; margin:10px 0 5px;'>Покриття</p>", unsafe_allow_html=True)
        st.markdown("<p style='text-align:center; font-size:32px; color:white; font-weight:bold;'>2000–2024</p>", unsafe_allow_html=True)
    
    with col3:
        st.image("https://img.icons8.com/fluency/96/00ffff/database.png", width=80)
        st.markdown("<p style='text-align:center; font-size:20px; color:#00ffff; margin:10px 0 5px;'>Даних</p>", unsafe_allow_html=True)
        st.markdown("<p style='text-align:center; font-size:32px; color:white; font-weight:bold;'>2.8 ТБ</p>", unsafe_allow_html=True)
    
    with col4:
        st.image("https://img.icons8.com/fluency/96/00ffff/security-shield-green.png", width=80)
        st.markdown("<p style='text-align:center; font-size:20px; color:#00ffff; margin:10px 0 5px;'>Статус</p>", unsafe_allow_html=True)
        st.markdown("<p style='text-align:center; font-size:32px; color:#00ff88; font-weight:bold;'>ОНЛАЙН</p>", unsafe_allow_html=True)

    st.markdown("<br><br>", unsafe_allow_html=True)
    st.success("Система активована • Готовність: 100% • Режим: Бойовий")