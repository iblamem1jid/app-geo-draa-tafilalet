import streamlit as st
import geopandas as gpd
import folium
from streamlit_folium import st_folium
import requests
import plotly.express as px
import pandas as pd
from datetime import datetime

# ─── Configuration de la page ───────────────────────────────────────────────
st.set_page_config(
    page_title="Météo Drâa-Tafilalet",
    page_icon="🌍",
    layout="wide"
)

st.title("🌍 Application Géospatiale — Drâa-Tafilalet")
st.markdown("Prévisions météorologiques et visualisation cartographique")

# ─── Chargement des données ──────────────────────────────────────────────────
@st.cache_data
def load_data():
    regions   = gpd.read_file("data/Regions_WGS84.shp")
    provinces = gpd.read_file("data/Provinces_WGS84.shp")
    communes  = gpd.read_file("data/communes_WGS84.shp")
    return regions, provinces, communes

regions, provinces, communes = load_data()

# ─── MODULE 1 : Navigation administrative ───────────────────────────────────
st.sidebar.header("📍 Navigation administrative")

liste_regions = sorted(regions["libelle_fr"].dropna().unique().tolist())
region_selectionnee = st.sidebar.selectbox("Région", liste_regions,
    index=liste_regions.index("Drâa-Tafilalet") if "Drâa-Tafilalet" in liste_regions else 0)

provinces_region = provinces[provinces["region_fr"] == region_selectionnee]
liste_provinces = sorted(provinces_region["libelle_fr"].dropna().unique().tolist())
province_selectionnee = st.sidebar.selectbox("Province", liste_provinces)

communes_province = communes[communes["FIRST_prov"] == province_selectionnee]
liste_communes = sorted(communes_province["FIRST_com_"].dropna().unique().tolist())
commune_selectionnee = st.sidebar.selectbox("Commune", liste_communes)

st.sidebar.markdown("---")
niveau = st.sidebar.radio("Niveau d'analyse", ["Région", "Province", "Commune"])

if niveau == "Région":
    entite = regions[regions["libelle_fr"] == region_selectionnee]
    nom_entite = region_selectionnee
elif niveau == "Province":
    entite = provinces[provinces["libelle_fr"] == province_selectionnee]
    nom_entite = province_selectionnee
else:
    entite = communes[communes["FIRST_com_"] == commune_selectionnee]
    nom_entite = commune_selectionnee

# ─── Résumé ──────────────────────────────────────────────────────────────────
col1, col2, col3 = st.columns(3)
col1.metric("Région",   region_selectionnee)
col2.metric("Province", province_selectionnee)
col3.metric("Commune",  commune_selectionnee)

st.info(f"📌 Entité active : **{nom_entite}** (niveau : {niveau})")

# ─── MODULE 2 : Carte Folium ─────────────────────────────────────────────────
st.subheader("🗺️ Carte interactive")

bounds = entite.total_bounds
centre_lat = (bounds[1] + bounds[3]) / 2
centre_lon = (bounds[0] + bounds[2]) / 2

m = folium.Map(
    location=[centre_lat, centre_lon],
    zoom_start=8 if niveau == "Région" else (10 if niveau == "Province" else 12),
    tiles="OpenStreetMap"
)

folium.TileLayer(
    tiles="https://tile.opentopomap.org/{z}/{x}/{y}.png",
    attr="OpenTopoMap",
    name="🏔️ Modèle Numérique de Terrain",
    overlay=False,
    control=True
).add_to(m)

folium.GeoJson(
    entite,
    name=f"📍 {nom_entite}",
    style_function=lambda x: {
        "fillColor": "none",
        "color": "#FF4B4B",
        "weight": 3,
        "dashArray": "5, 5"
    },
    tooltip=folium.GeoJsonTooltip(
        fields=["libelle_fr"] if niveau != "Commune" else ["FIRST_com_"],
        aliases=["Nom :"],
        sticky=True
    )
).add_to(m)

m.fit_bounds([[bounds[1], bounds[0]], [bounds[3], bounds[2]]])
folium.LayerControl().add_to(m)

st_folium(m, width=1100, height=550)

# ─── MODULE 3 : Données climatiques ─────────────────────────────────────────
st.subheader("🌡️ Prévisions météorologiques — 15 jours")

@st.cache_data(ttl=3600)
def get_meteo(lat, lon):
    url = (
        f"https://api.open-meteo.com/v1/forecast"
        f"?latitude={lat}&longitude={lon}"
        f"&daily=temperature_2m_max,temperature_2m_min,precipitation_sum"
        f"&timezone=Africa%2FCasablanca"
        f"&forecast_days=15"
    )
    response = requests.get(url)
    data = response.json()
    df = pd.DataFrame({
        "Date"         : pd.to_datetime(data["daily"]["time"]),
        "Temp_Max (°C)": data["daily"]["temperature_2m_max"],
        "Temp_Min (°C)": data["daily"]["temperature_2m_min"],
        "Précipitations (mm)": data["daily"]["precipitation_sum"]
    })
    return df

# Récupérer les données météo
with st.spinner("Chargement des données météo..."):
    df_meteo = get_meteo(centre_lat, centre_lon)

# Sélecteur de paramètre
parametre = st.radio(
    "Paramètre climatique",
    ["🌡️ Température", "🌧️ Précipitations"],
    horizontal=True
)

if "Température" in parametre:
    # Graphique température
    fig = px.line(
        df_meteo,
        x="Date",
        y=["Temp_Max (°C)", "Temp_Min (°C)"],
        title=f"Température à 2m — {nom_entite}",
        labels={"value": "Température (°C)", "variable": "Paramètre"},
        markers=True,
        color_discrete_map={
            "Temp_Max (°C)": "#FF4B4B",
            "Temp_Min (°C)": "#4B9EFF"
        }
    )
    fig.update_layout(
        xaxis_title="Date",
        yaxis_title="Température (°C)",
        hovermode="x unified",
        legend_title="Légende"
    )
else:
    # Graphique précipitations
    fig = px.bar(
        df_meteo,
        x="Date",
        y="Précipitations (mm)",
        title=f"Précipitations cumulées — {nom_entite}",
        labels={"Précipitations (mm)": "Précipitations (mm)"},
        color="Précipitations (mm)",
        color_continuous_scale="Blues"
    )
    fig.update_layout(
        xaxis_title="Date",
        yaxis_title="Précipitations (mm)",
        hovermode="x unified"
    )

st.plotly_chart(fig, use_container_width=True)

# Tableau des données
with st.expander("📊 Voir les données brutes"):
    df_meteo["Date"] = df_meteo["Date"].dt.strftime("%d/%m/%Y")
    st.dataframe(df_meteo, use_container_width=True)