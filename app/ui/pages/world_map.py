# app/ui/pages/world_map.py — ФІНАЛЬНА ВЕРСІЯ: ЛЕГЕНДА ГОРИЗОНТАЛЬНО ПІД КАРТОЮ
import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np
from pathlib import Path

@st.cache_data(ttl=3600)
def load_all_data():
    data_path = Path("app/data")
    dfs = []

    # === 1. Військові витрати ===
    mil_path = data_path / "API_MS.MIL.XPND.GD.ZS_DS2_en_csv_v2_216288.csv"
    if mil_path.exists():
        mil = pd.read_csv(mil_path, skiprows=4)
        mil = mil.melt(id_vars=["Country Code"], var_name="Year", value_name="MilitaryExp_GDP")
        mil = mil[["Country Code", "Year", "MilitaryExp_GDP"]]
        mil = mil[mil["Year"].str.isnumeric()]
        mil["Year"] = mil["Year"].astype(int)
        mil = mil[mil["Year"] >= 2000]
        dfs.append(mil)

    # === 2. Вбивства ===
    hom_path = data_path / "API_VC.IHR.PSRC.P5_DS2_en_csv_v2_128274.csv"
    if hom_path.exists():
        hom = pd.read_csv(hom_path, skiprows=4)
        hom = hom.melt(id_vars=["Country Code"], var_name="Year", value_name="HomicideRate")
        hom = hom[["Country Code", "Year", "HomicideRate"]]
        hom = hom[hom["Year"].str.isnumeric()]
        hom["Year"] = hom["Year"].astype(int)
        dfs.append(hom)

    # === 3. Конфлікти (UCDP) ===
    conf_path = data_path / "BattleDeaths_v25_1_conf.csv"
    if conf_path.exists():
        conf = pd.read_csv(conf_path)
        if all(col in conf.columns for col in ["year", "bd_best", "gwno_loc"]):
            temp = conf[["year", "bd_best", "gwno_loc"]].copy()
            gwno_to_iso = {200: "UKR", 365: "RUS", 840: "USA", 710: "CHN", 220: "FRA", 255: "DEU", 750: "IRN", 645: "IRQ", 651: "EGY", 663: "SYR", 775: "IND", 770: "PAK", 630: "SAU"}
            temp["Country Code"] = temp["gwno_loc"].map(gwno_to_iso)
            temp = temp.dropna(subset=["Country Code"])
            temp = temp[["year", "bd_best", "Country Code"]]
            temp.columns = ["Year", "ConflictDeaths", "Country Code"]
            temp["ConflictDeaths"] = pd.to_numeric(temp["ConflictDeaths"], errors='coerce').fillna(0)
            dfs.append(temp)

    # === 4. ВПО ===
    idp_path = data_path / "idmc.csv"
    if idp_path.exists():
        idp = pd.read_csv(idp_path)
        if all(col in idp.columns for col in ["Country Code", "Year", "InternalDisplacement_Total"]):
            idp = idp[["Country Code", "Year", "InternalDisplacement_Total"]]
            idp["Year"] = idp["Year"].astype(int)
            dfs.append(idp)

    # === 5. Тероризм ===
    terr_path = data_path / "terrorism.csv"
    if terr_path.exists():
        terr = pd.read_csv(terr_path)
        iso_map = pd.read_csv(data_path / "homicide_clean.csv")[["Country Name", "Country Code"]].drop_duplicates()
        terr = terr.merge(iso_map, left_on="Country", right_on="Country Name", how="left")
        terr = terr.groupby(["Country Code", "Year"])["TerrorismDeaths"].sum().reset_index()
        dfs.append(terr)

    if not dfs:
        return pd.DataFrame()

    df = dfs[0]
    for d in dfs[1:]:
        df = df.merge(d, on=["Country Code", "Year"], how="outer")

    df = df.fillna(0)
    df["Year"] = df["Year"].astype(int)

    # GSI Індекс
    df["GSI"] = (
        np.log1p(df.get("ConflictDeaths", 0)) * 25 +
        np.log1p(df.get("TerrorismDeaths", 0)) * 18 +
        np.log1p(df.get("InternalDisplacement_Total", 0)) * 0.00008 +
        df.get("HomicideRate", 0) * 1.5 +
        df.get("MilitaryExp_GDP", 0) * 4
    ).clip(0, 100).round(1)

    return df

def show():
    st.markdown("""
    <div style="text-align: center; padding: 25px; background: linear-gradient(135deg, rgba(0,255,255,0.12), rgba(10,20,40,0.95)); 
                border-radius: 25px; border: 2px solid #00ffff; box-shadow: 0 0 40px #00ffff30; margin: 20px 0;">
        <h1 style="color: #00ffff; font-size: 48px; text-shadow: 0 0 20px #00ffff; margin:0;">ГЛОБАЛЬНА КАРТА ЗАГРОЗ</h1>
        <p style="color: #94a3b8; font-size: 18px; margin:10px 0;">GSI Index • 2000–2024 • Реальні дані</p>
    </div>
    """, unsafe_allow_html=True)

    df = load_all_data()
    if df.empty or "Year" not in df.columns:
        st.error("Не вдалося завантажити дані")
        return

    # ГОЛОВНИЙ КОНТЕЙНЕР
    with st.container():
        col_map, col_sidebar = st.columns([4, 1])

        with col_sidebar:
            years = sorted(df["Year"].unique())
            selected_year = st.selectbox("Рік", years, index=len(years)-1, key="year_select")
            df_year = df[df["Year"] == selected_year].copy()

            st.markdown("### ТОП-5 загроз")
            top5 = df_year.nlargest(5, "GSI")[["Country Code", "GSI"]]
            for _, row in top5.iterrows():
                color = "#ff0033" if row["GSI"] > 80 else "#ff8800" if row["GSI"] > 60 else "#ffff00"
                st.markdown(f"""
                <div style="background: rgba(255,0,51,0.08); padding: 12px; border-radius: 12px; border-left: 5px solid {color}; margin: 8px 0;">
                    <p style="margin:0; color:{color}; font-weight:bold; font-size:16px;">{row['Country Code']}</p>
                    <p style="margin:0; font-size:24px; color:white; font-weight:bold;">{row['GSI']}</p>
                </div>
                """, unsafe_allow_html=True)

        with col_map:
            hover_cols = ["GSI"]
            for col in ["ConflictDeaths", "TerrorismDeaths", "InternalDisplacement_Total"]:
                if col in df_year.columns:
                    hover_cols.append(col)

            fig = px.choropleth(
                df_year,
                locations="Country Code",
                color="GSI",
                hover_name="Country Code",
                hover_data=hover_cols,
                color_continuous_scale=["#00ff88", "#aaff00", "#ffff00", "#ff8800", "#ff0033"],
                range_color=(0, 100),
                height=720
            )
            fig.update_layout(
                geo=dict(bgcolor='rgba(0,0,0,0)', lakecolor='#0f172a'),
                paper_bgcolor='rgba(0,0,0,0)',
                margin=dict(l=0, r=0, t=0, b=0)
            )
            st.plotly_chart(fig, use_container_width=True)

    # ГОРИЗОНТАЛЬНА ЛЕГЕНДА + ПІДПИС ПІД КАРТОЮ
    st.markdown("""
    <div style="text-align: center; padding: 15px; background: rgba(0,255,255,0.05); border-radius: 15px; border: 1px solid #00ffff30; margin: 20px 0;">
        <div style="display: flex; justify-content: center; gap: 30px; flex-wrap: wrap; font-size: 16px;">
            <span><span style="color:#00ff88; font-size:28px;">■</span> Низький ризик</span>
            <span><span style="color:#aaff00; font-size:28px;">■</span> Помірний</span>
            <span><span style="color:#ffff00; font-size:28px;">■</span> Підвищений</span>
            <span><span style="color:#ff8800; font-size:28px;">■</span> Високий</span>
            <span><span style="color:#ff0033; font-size:28px;">■</span> Критичний</span>
        </div>
        <p style="margin: 15px 0 0; color: #94a3b8; font-size: 14px;">
            Дані за <strong>{year}</strong> рік • Джерела: World Bank, UCDP, IDMC, GTD
        </p>
    </div>
    """.format(year=selected_year), unsafe_allow_html=True)