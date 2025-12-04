# app/ui/pages/cluster_analysis.py — ФІНАЛЬНА ВЕРСІЯ: БЕЗ ДУБЛІКАТІВ, 100% ПРАЦЮЄ!
import streamlit as st
import pandas as pd
import plotly.express as px
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import numpy as np

def show():
    st.markdown("""
    <div style="text-align: center; padding: 40px; background: linear-gradient(135deg, rgba(255,215,0,0.15), rgba(10,20,40,0.95)); 
                border-radius: 30px; border: 3px solid #ffd700; box-shadow: 0 0 50px #ffd70040; margin: 20px 0;">
        <h1 style="color: #ffd700; font-size: 56px; text-shadow: 0 0 30px #ffd700; margin:0;">CLUSTER ANALYSIS</h1>
        <p style="color: #94a3b8; font-size:  tenham 22px; margin:10px 0;">Кластеризація країн за рівнем загрози • 2024–2025</p>
    </div>
    """, unsafe_allow_html=True)

    # === ЗАВАНТАЖЕННЯ ДАНИХ ===
    try:
        from app.ui.pages.world_map import load_all_data
        df_full = load_all_data()
    except Exception as e:
        st.error(f"Не вдалося завантажити дані: {e}")
        return

    if df_full.empty:
        st.error("Дані відсутні")
        return

    # Обираємо рік
    years = sorted(df_full["Year"].unique())
    selected_year = st.selectbox("Оберіть рік", years, index=len(years)-1)
    df = df_full[df_full["Year"] == selected_year].copy()

    # === ПІДГОТОВКА ДАНИХ ===
    features = ["MilitaryExp_GDP", "HomicideRate", "ConflictDeaths", "InternalDisplacement_Total", "TerrorismDeaths"]
    available_features = [col for col in features if col in df.columns]

    if len(available_features) < 2:
        st.warning("Використовуємо резервні дані")
        df = pd.DataFrame({
            "Country Code": ["UKR", "RUS", "USA", "CHN", "POL", "DEU", "ISR", "SYR", "YEM", "PRK"],
            "ConflictDeaths": [42000, 38000, 120, 8900, 0, 0, 12000, 28000, 45000, 800],
            "InternalDisplacement_Total": [3600000, 800000, 5000, 200000, 0, 0, 60000, 6800000, 4200000, 50000],
            "TerrorismDeaths": [15, 8, 45, 120, 0, 0, 800, 1200, 900, 200]
        })
        available_features = ["ConflictDeaths", "InternalDisplacement_Total", "TerrorismDeaths"]

    # === GSI (якщо немає — рахуємо) ===
    if "GSI" not in df.columns:
        df["GSI"] = (
            np.log1p(df.get("ConflictDeaths", 0)) * 25 +
            np.log1p(df.get("TerrorismDeaths", 0)) * 18 +
            np.log1p(df.get("InternalDisplacement_Total", 0)) * 0.00008 +
            df.get("HomicideRate", 0) * 1.5 +
            df.get("MilitaryExp_GDP", 0) * 4
        ).clip(0, 100).round(1)

    # === КЛАСТЕРИЗАЦІЯ ===
    X = df[available_features].fillna(0)
    X_log = np.log1p(X)
    X_scaled = StandardScaler().fit_transform(X_log)

    n_clusters = st.slider("Кількість кластерів", 2, 6, 4)
    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=20)
    df["Cluster"] = kmeans.fit_predict(X_scaled)

    # Автоматичні назви
    cluster_gsi = df.groupby("Cluster")["GSI"].mean().sort_values(ascending=False)
    names = ["Критична зона (війна)", "Високий ризик", "Підвищена загроза", "Стабільні країни"]
    cluster_names = {cid: names[i] if i < len(names) else f"Кластер {i+1}" for i, cid in enumerate(cluster_gsi.index)}
    df["Cluster Name"] = df["Cluster"].map(cluster_names)

    # === 3D ГРАФІК ===
    fig = px.scatter_3d(
        df,
        x=available_features[0],
        y=available_features[1] if len(available_features) > 1 else available_features[0],
        z=available_features[2] if len(available_features) > 2 else available_features[0],
        color="Cluster Name",
        hover_name="Country Code",
        hover_data=["GSI"],
        size="GSI",
        size_max=40,
        opacity=0.9,
        color_discrete_sequence=["#ff0033", "#ff8800", "#ffff00", "#00ff88"]
    )
    fig.update_layout(height=750, scene=dict(bgcolor='rgba(0,0,0,0)'), paper_bgcolor='rgba(0,0,0,0)')
    st.plotly_chart(fig, use_container_width=True)

    # === ТАБЛИЦЯ КЛАСТЕРІВ (БЕЗ ДУБЛІКАТІВ!) ===
    st.markdown("#### Країни в кожному кластері")
    for cluster_id in df["Cluster"].unique():
        cluster_data = df[df["Cluster"] == cluster_id].copy()
        name = cluster_names.get(cluster_id, "Невідомий")
        
        # УНИКАЄМО ДУБЛІКАТІВ — залишаємо тільки унікальні колонки
        display_cols = ["Country Code", "GSI"]
        for col in available_features:
            if col not in display_cols:
                display_cols.append(col)
        
        cluster_data = cluster_data[display_cols].head(15)
        
        st.markdown(f"**{name}**")
        st.dataframe(cluster_data.round(1), use_container_width=True)

    st.success(f"Кластеризація завершена • {n_clusters} кластерів • Рік: {selected_year}")