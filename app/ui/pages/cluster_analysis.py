# app/ui/pages/cluster_analysis.py — ФІНАЛЬНА ВЕРСІЯ: БЕЗ ПОМИЛОК, ВСЕ ВИДИМО, ЧОРНИЙ РІК

import streamlit as st
import pandas as pd
import plotly.express as px
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import numpy as np

def show():
    # === ГЛОБАЛЬНИЙ СТИЛЬ + ЧОРНИЙ ТЕКСТ У SELECTBOX ===
    st.markdown("""
    <style>
        .stApp { background: linear-gradient(135deg, #0b0e17 0%, #1a1f2e 100%) !important; }
        h1, h2, h3, h4 { color: #00d4ff !important; text-shadow: 0 0 15px #00d4ff50 !important; }
        div[data-baseweb="select"] > div {
            background: white !important;
            color: black !important;
            font-weight: 900 !important;
            border: 3px solid #00d4ff !important;
            border-radius: 15px !important;
            box-shadow: 0 0 20px #00d4ff70 !important;
        }
        div[data-baseweb="select"] svg { fill: black !important; }
        ul[role="listbox"] li { color: black !important; background: white !important; font-weight: bold !important; }
    </style>
    """, unsafe_allow_html=True)

    # === Заголовок ===
    st.markdown("""
        <div style="text-align: center; padding: 40px; background: linear-gradient(135deg, rgba(0,212,255,0.18), rgba(11,14,23,0.95));
                    border-radius: 30px; border: 3px solid #00d4ff; box-shadow: 0 0 60px #00d4ff70; margin: 20px 0;">
            <h1 style="color: #00d4ff; font-size: 58px; text-shadow: 0 0 35px #00d4ff; margin:0;">CLUSTER ANALYSIS</h1>
            <p style="color: #94a3b8; font-size: 24px;">Кластеризація країн за рівнем загрози • 2024–2026</p>
        </div>
    """, unsafe_allow_html=True)

    # === Дані ===
    try:
        from app.ui.pages.world_map import load_all_data
        df_full = load_all_data()
    except Exception as e:
        st.error(f"Не вдалося завантажити дані: {e}")
        return

    if df_full is None or df_full.empty:
        st.error("Дані відсутні")
        return

    years = sorted(df_full["Year"].unique())
    selected_year = st.selectbox("Оберіть рік", years, index=len(years)-1)
    df = df_full[df_full["Year"] == selected_year].copy()

    # === Фічі + резервні дані ===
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

    # === GSI ===
    if "GSI" not in df.columns:
        df["GSI"] = (
            np.log1p(df.get("ConflictDeaths", 0)) * 25 +
            np.log1p(df.get("TerrorismDeaths", 0)) * 18 +
            np.log1p(df.get("InternalDisplacement_Total", 0)) * 0.00008 +
            df.get("HomicideRate", 0) * 1.5 +
            df.get("MilitaryExp_GDP", 0) * 4
        ).clip(0, 100).round(1)

    # === Кластеризація ===
    X = df[available_features].fillna(0)
    X_log = np.log1p(X)
    X_scaled = StandardScaler().fit_transform(X_log)
    n_clusters = st.slider("Кількість кластерів", 2, 4, 4)

    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=20)
    df["Cluster"] = kmeans.fit_predict(X_scaled)
    cluster_gsi = df.groupby("Cluster")["GSI"].mean().sort_values(ascending=False)
    names = ["Критична зона (війна)", "Високий ризик", "Підвищена загроза", "Стабільні країни"]
    cluster_names = {cid: names[i] for i, cid in enumerate(cluster_gsi.index)}
    df["Cluster Name"] = df["Cluster"].map(cluster_names)

    # === 3D ГРАФІК — 100% БЕЗ ПОМИЛОК ===
    fig = px.scatter_3d(
        df,
        x=available_features[0],
        y=available_features[1] if len(available_features) > 1 else available_features[0],
        z=available_features[2] if len(available_features) > 2 else "GSI",
        color="Cluster Name",
        hover_name="Country Code",
        hover_data={"GSI": True, "Cluster Name": False},
        size="GSI",
        size_max=50,
        opacity=0.95,
        color_discrete_sequence=["#ff0044", "#ff6600", "#ffdd00", "#00ff88"]
    )

    # Біла обводка точок
    fig.update_traces(marker=dict(line=dict(width=2.5, color="white")))

    # ПРАВИЛЬНИЙ СИНТАКСИС ДЛЯ ОСЕЙ (без titlefont!)
    fig.update_layout(
        height=850,
        scene=dict(
            bgcolor="#0b0e17",
            xaxis=dict(
                title=dict(text=available_features[0], font=dict(color="#00d4ff", size=16)),
                tickfont=dict(color="#00d4ff"),
                gridcolor="#1a3a5e",
                zerolinecolor="#00d4ff",
                backgroundcolor="rgba(11,14,23,0.8)",
                showbackground=True
            ),
            yaxis=dict(
                title=dict(text=available_features[1] if len(available_features)>1 else available_features[0], 
                          font=dict(color="#00d4ff", size=16)),
                tickfont=dict(color="#00d4ff"),
                gridcolor="#1a3a5e",
                zerolinecolor="#00d4ff",
                backgroundcolor="rgba(11,14,23,0.8)",
                showbackground=True
            ),
            zaxis=dict(
                title=dict(text=available_features[2] if len(available_features)>2 else "GSI",
                          font=dict(color="#00d4ff", size=16)),
                tickfont=dict(color="#00d4ff"),
                gridcolor="#1a3a5e",
                zerolinecolor="#00d4ff",
                backgroundcolor="rgba(11,14,23,0.8)",
                showbackground=True
            )
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        legend=dict(
            title=dict(text="Рівень загрози", font=dict(color="#00d4ff", size=16)),
            font=dict(color="white", size=14),
            bgcolor="rgba(11,14,23,0.9)",
            bordercolor="#00d4ff",
            borderwidth=2
        )
    )

    st.plotly_chart(fig, use_container_width=True)

    # === Таблиці ===
    st.markdown("#### Країни в кожному кластері")
    for cluster_id in sorted(df["Cluster"].unique()):
        name = cluster_names.get(cluster_id, "Невідомий")
        cols = ["Country Code", "GSI"] + [c for c in available_features if c not in ["Country Code", "GSI"]]
        data = df[df["Cluster"] == cluster_id][cols].head(20)
        st.markdown(f"<h3 style='color:#00d4ff; text-shadow:0 0 12px #00d4ff70;'>{name}</h3>", unsafe_allow_html=True)
        st.dataframe(data.round(1), use_container_width=True)

    # === Фінальний блок ===
    st.markdown(f"""
        <div style="text-align: center; margin: 70px 0; padding: 40px;
                    background: linear-gradient(90deg, rgba(0,212,255,0.25), rgba(0,212,255,0.5));
                    border: 4px solid #00d4ff; border-radius: 35px; box-shadow: 0 0 80px #00d4ff90;">
            <h1 style="color: black; font-weight: 900; font-size: 88px; margin:0; text-shadow: 0 4px 12px black;">
                РІК: {selected_year}
            </h1>
            <p style="color: #00d4ff; font-size: 28px; font-weight: bold; text-shadow: 0 0 20px #00d4ff;">
                Кластеризація завершена • {n_clusters} кластери • GSI динамічний
            </p>
        </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    show()
