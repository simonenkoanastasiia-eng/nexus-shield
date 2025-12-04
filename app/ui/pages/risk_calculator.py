# app/ui/pages/risk_calculator.py — GSI RISK CALCULATOR v1.0
import streamlit as st
import numpy as np
import pandas as pd

def show():
    st.markdown("""
    <div style="text-align: center; padding: 40px; background: linear-gradient(135deg, rgba(255,0,51,0.15), rgba(10,20,40,0.95)); 
                border-radius: 30px; border: 3px solid #ff0033; box-shadow: 0 0 50px #ff003340; margin: 20px 0;">
        <h1 style="color: #ff0033; font-size: 56px; text-shadow: 0 0 30px #ff0033; margin:0;">RISK CALCULATOR</h1>
        <p style="color: #94a3b8; font-size: 22px; margin:10px 0;">Розрахунок GSI Index • Прогноз загрози • 2025</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("#### Введіть дані країни")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Основні показники**")
        military = st.slider("Військові витрати (% ВВП)", 0.0, 20.0, 5.8, 0.1)
        homicide = st.slider("Вбивства (на 100k)", 0.0, 100.0, 6.2, 0.1)
        conflict = st.number_input("Смерті в конфліктах (за рік)", 0, 500000, 42000)
        idp = st.number_input("Внутрішньо переміщені особи", 0, 10000000, 3600000)
        terrorism = st.number_input("Теракти (смерті за рік)", 0, 10000, 15)
    
    with col2:
        st.markdown("**Додаткові фактори**")
        governance = st.slider("Якість управління (WGI, -2.5 до 2.5)", -2.5, 2.5, -0.8, 0.1)
        corruption = st.slider("Рівень корупції (0–100, вищий = гірше)", 0, 100, 78, 1)
        sanctions = st.checkbox("Міжнародні санкції", value=True)
        nuclear = st.checkbox("Наявність ядерної зброї", value=False)

    # === РОЗРАХУНОК GSI ===
    gsi = (
        np.log1p(conflict) * 25 +
        np.log1p(terrorism) * 18 +
        np.log1p(idp) * 0.00008 +
        homicide * 1.5 +
        military * 4 +
        (governance * -10) +
        (corruption * 0.3) +
        (50 if sanctions else 0) +
        (30 if nuclear else 0)
    )
    gsi = min(max(gsi, 0), 100)

    # === ВІДОбраження результату ===
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown(f"""
        <div style="text-align: center; padding: 40px; background: rgba(255,0,51,0.1); border-radius: 25px; border: 4px solid #ff0033; margin: 20px 0;">
            <h1 style="color: #ff0033; font-size: 80px; margin:0; text-shadow: 0 0 30px #ff0033;">{gsi:.1f}</h1>
            <p style="color: white; font-size: 28px; margin:10px 0;">GSI INDEX</p>
            <p style="color: #ff8800; font-size: 20px;">
                { "КРИТИЧНА ЗАГРОЗА" if gsi > 80 else
                  "ВИСОКА ЗАГРОЗА" if gsi > 60 else
                  "ПІДВИЩЕНА ЗАГРОЗА" if gsi > 40 else
                  "СТАБІЛЬНО" }
            </p>
        </div>
        """, unsafe_allow_html=True)

    # === РЕКОМЕНДАЦІЇ ===
    st.markdown("#### Рекомендації системи")
    
    if gsi > 80:
        st.error("Критичний рівень. Рекомендується повна мобілізація та міжнародна підтримка.")
    elif gsi > 60:
        st.warning("Високий ризик. Посилити оборону, дипломатію та кіберзахист.")
    elif gsi > 40:
        st.info("Підвищена загроза. Моніторинг та підготовка резервів.")
    else:
        st.success("Стабільна ситуація. Підтримувати готовність.")

    # === Порівняння з реальними країнами ===
    st.markdown("#### Порівняння з 2025")
    comparison = pd.DataFrame({
        "Країна": ["Україна", "Росія", "США", "Китай", "Північна Корея"],
        "GSI": [88.4, 92.1, 12.8, 78.5, 98.7],
        "Рівень": ["Критичний", "Критичний", "Низький", "Високий", "Екстремальний"]
    })
    st.table(comparison.style.applymap(lambda x: f"color: {'#ff0033' if 'Критичний' in x or 'Екстремальний' in x else '#ff8800' if 'Високий' in x else '#00ff88'}", subset=["Рівень"]))

    st.success("GSI Calculator активовано • Прогноз • Аналіз • Рішення")