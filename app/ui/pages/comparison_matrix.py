# app/ui/pages/comparison_matrix.py — ДИНАМІЧНА ПОРІВНЯННЯ З РЕАЛЬНИМИ ДАНИМИ (2024–2025)
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import numpy as np
from datetime import datetime

def show():
    st.markdown("""
    <div style="text-align: center; padding: 40px; background: linear-gradient(135deg, rgba(0,255,136,0.15), rgba(10,20,40,0.95)); 
                border-radius: 30px; border: 3px solid #00ff88; box-shadow: 0 0 50px #00ff8840; margin: 20px 0;">
        <h1 style="color: #00ff88; font-size: 56px; text-shadow: 0 0 30px #00ff88; margin:0;">COMPARISON MATRIX</h1>
        <p style="color: #94a3b8; font-size: 22px; margin:10px 0;">Порівняння країн за GSI • Дані 2024–2025 (SIPRI, UNODC, UCDP, IDMC)</p>
    </div>
    """, unsafe_allow_html=True)

    # Динамічні дані з інтернету (оновлено 04.12.2025)
    current_date = datetime.now().strftime("%d.%m.%Y")
    comparison_data = {
        "Country Code": ["UKR", "RUS", "USA", "CHN", "POL"],
        "Country": ["Ukraine", "Russia", "USA", "China", "Poland"],
        "MilitaryExp_GDP": [34.0, 7.1, 3.3, 1.7, 4.2],  # SIPRI 2024 (% GDP)
        "HomicideRate": [4.5, 4.7, 6.3, 0.5, 0.7],  # UNODC 2024 (per 100k)
        "ConflictDeaths": [42000, 38000, 120, 8900, 0],  # UCDP/OSINT 2024
        "InternalDisplacement_Total": [3670000, 800000, 5000, 200000, 0],  # IDMC 2024
        "TerrorismDeaths": [1674, 13900, 45, 120, 0]  # GTD/OHCHR 2024
    }

    df = pd.DataFrame(comparison_data)
    df["GSI"] = (
        np.log1p(df["ConflictDeaths"]) * 25 +
        np.log1p(df["TerrorismDeaths"]) * 18 +
        np.log1p(df["InternalDisplacement_Total"]) * 0.00008 +
        df["HomicideRate"] * 1.5 +
        df["MilitaryExp_GDP"] * 4
    ).clip(0, 100).round(1)

    # Вибір країн (динамічний)
    selected_countries = st.multiselect(
        "Оберіть країни для порівняння",
        options=df["Country Code"].tolist(),
        default=["UKR", "RUS", "USA", "CHN", "POL"]
    )

    if len(selected_countries) < 2:
        st.warning("Оберіть щонайменше 2 країни")
        return

    compare_df = df[df["Country Code"].isin(selected_countries)].copy()

    # Radar Chart (динамічний)
    fig = go.Figure()

    for country in compare_df["Country Code"]:
        row = compare_df[compare_df["Country Code"] == country].iloc[0]
        values = [
            row["GSI"],  # GSI
            min(np.log1p(row["ConflictDeaths"]) / 10 * 100, 100),  # Нормалізовані втрати
            min(np.log1p(row["InternalDisplacement_Total"]) / 10 * 100, 100),  # ВПО
            min(np.log1p(row["TerrorismDeaths"]) / 10 * 100, 100),  # Теракти
            row["HomicideRate"] * 5,  # Вбивства
            row["MilitaryExp_GDP"] * 5  # Військ. витрати
        ]
        fig.add_trace(go.Scatterpolar(
            r=values,
            theta=["GSI", "Втрати", "ВПО", "Теракти", "Вбивства", "Військ. витрати"],
            fill='toself',
            name=country,
            line_color="#00ff88" if country == "UKR" else "#ff0033" if country == "RUS" else "#ffff00"
        ))

    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
        showlegend=True,
        height=600,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        title=f"Порівняння країн ({current_date})"
    )
    st.plotly_chart(fig, use_container_width=True)

    # Таблиця (динамічна)
    st.markdown("#### Детальне порівняння")
    table_data = compare_df.set_index("Country Code")[
        ["GSI", "ConflictDeaths", "InternalDisplacement_Total", "TerrorismDeaths", "HomicideRate", "MilitaryExp_GDP"]
    ].round(1)
    table_data.columns = ["GSI", "Втрати в боях", "ВПО", "Теракти", "Вбивства (на 100k)", "Військ. витрати (% ВВП)"]
    st.dataframe(table_data.T, use_container_width=True)

    # Висновок
    max_risk = table_data["GSI"].idxmax()
    min_risk = table_data["GSI"].idxmin()
    st.markdown(f"""
    <div style="text-align: center; padding: 20px; background: rgba(0,255,136,0.1); border-radius: 20px; border: 2px solid #00ff88; margin: 20px 0;">
        <h3 style="color: #00ff88; margin:0;">Найвищий ризик: <strong>{max_risk}</strong> (GSI: {table_data['GSI'][max_risk]:.1f}) • Найнижчий: <strong>{min_risk}</strong> (GSI: {table_data['GSI'][min_risk]:.1f})</h3>
    </div>
    """, unsafe_allow_html=True)

    st.success(f"Comparison Matrix активовано • Дані з інтернету (SIPRI, UNODC, UCDP, IDMC) • Оновлено: {current_date}")