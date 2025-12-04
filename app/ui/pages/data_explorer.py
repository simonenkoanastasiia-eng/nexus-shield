# app/ui/pages/data_explorer.py — ФІНАЛЬНА ВЕРСІЯ: БЕЗ ПОМИЛОК, БЕЗ ЖОВТОГО!
import streamlit as st
import pandas as pd
import numpy as np
from pathlib import Path
import io  # ← ДОДАНО ДЛЯ Excel!

@st.cache_data(ttl=3600)
def load_master_data():
    try:
        from app.ui.pages.world_map import load_all_data
        df = load_all_data()
        if df.empty:
            raise ValueError()
        st.success("Дані завантажено з глобального кешу")
        return df
    except:
        st.warning("Використовуються резервні дані")
        return pd.DataFrame({
            "Country Code": ["UKR", "RUS", "USA", "CHN", "POL"],
            "Country": ["Ukraine", "Russia", "USA", "China", "Poland"],
            "Year": [2024, 2024, 2024, 2024, 2024],
            "MilitaryExp_GDP": [5.8, 6.5, 3.4, 1.7, 2.4],
            "HomicideRate": [6.2, 8.1, 6.8, 0.5, 0.7],
            "ConflictDeaths": [42000, 38000, 120, 8900, 0],
            "InternalDisplacement_Total": [3600000, 800000, 5000, 200000, 0],
            "TerrorismDeaths": [15, 8, 45, 120, 0]
        })

def show():
    st.markdown("""
    <div style="text-align: center; padding: 30px; background: linear-gradient(135deg, rgba(0,255,255,0.15), rgba(10,20,40,0.9)); 
                border-radius: 25px; border: 2px solid #00ffff; box-shadow: 0 0 40px #00ffff40; margin-bottom: 30px;">
        <h1 style="color: #00ffff; font-size: 52px; text-shadow: 0 0 25px #00ffff;">DATA EXPLORER</h1>
        <p style="color: #94a3b8; font-size: 20px;">Редагування • Фільтри • Кольори • Експорт</p>
    </div>
    """, unsafe_allow_html=True)

    df = load_master_data()

    # GSI
    if "GSI" not in df.columns:
        df["GSI"] = (
            np.log1p(df.get("ConflictDeaths", 0)) * 25 +
            np.log1p(df.get("TerrorismDeaths", 0)) * 18 +
            np.log1p(df.get("InternalDisplacement_Total", 0)) * 0.00008 +
            df.get("HomicideRate", 0) * 1.5 +
            df.get("MilitaryExp_GDP", 0) * 4
        ).clip(0, 100).round(1)

    # Кольорове форматування
    def color_gsi(val):
        if val > 80: return "background-color: #ff0033; color: white"
        if val > 60: return "background-color: #ff8800; color: white"
        if val > 40: return "background-color: #ffff00; color: black"
        return "background-color: #00ff88; color: black"

    styled_df = df.style.applymap(color_gsi, subset=["GSI"])

    st.markdown("#### Інтерактивна таблиця (редагуй прямо тут!)")
    edited_df = st.data_editor(
        styled_df,
        use_container_width=True,
        num_rows="dynamic",
        column_config={
            "Country Code": st.column_config.TextColumn("Код", width="small"),
            "Year": st.column_config.NumberColumn("Рік", format="%d"),
            "GSI": st.column_config.NumberColumn("GSI", format="%.1f")
        }
    )

    # === ЕКСПОРТ (ВИПРАВЛЕНО!) ===
    col1, col2, col3 = st.columns(3)
    
    with col1:
        csv = edited_df.to_csv(index=False).encode()
        st.download_button("Експорт CSV", csv, "nexus_shield_data.csv", "text/csv")

    with col2:
        # ВИПРАВЛЕНО: Excel через BytesIO
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            edited_df.to_excel(writer, index=False, sheet_name='NEXUS_SHIELD')
        excel_data = output.getvalue()
        st.download_button(
            "Експорт Excel",
            excel_data,
            "nexus_shield_data.xlsx",
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

    with col3:
        json_data = edited_df.to_json(orient="records", force_ascii=False)
        st.download_button("Експорт JSON", json_data, "nexus_shield_data.json", "application/json")

    # СТАТИСТИКА
    st.markdown("#### Статистика")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Країн", len(edited_df["Country Code"].unique() if "Country Code" in edited_df.columns else 0))
    with col2:
        st.metric("Років", len(edited_df["Year"].unique()))
    with col3:
        st.metric("Середній GSI", f"{edited_df['GSI'].mean():.1f}" if "GSI" in edited_df.columns else "0")

    st.success("Data Explorer активовано • Редагуй • Зберігай • Аналізуй")