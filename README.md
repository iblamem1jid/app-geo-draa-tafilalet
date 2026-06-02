# 🌍 Application Géospatiale — Drâa-Tafilalet

Application web interactive de prévisions météorologiques et visualisation 
cartographique de la région Drâa-Tafilalet (Maroc).

## Fonctionnalités
- 📍 Navigation administrative : Région → Province → Commune
- 🗺️ Carte interactive avec MNT (OpenTopoMap)
- 🌡️ Prévisions météo 15 jours (température et précipitations)
- 📊 Graphiques interactifs (courbes et histogrammes)

## Sources de données
- Découpage administratif : HCP Maroc (WGS84)
- MNT : OpenTopoMap (tiles XYZ)
- Météo : Open-Meteo API (https://open-meteo.com)

## Technologies utilisées
- Python, Streamlit, GeoPandas, Folium, Plotly, Requests

## Lancement local
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Lien de l'application déployée
https://app-geo-draa-tafilalet-jtp6se4emdzqp8qzyqvwvs.streamlit.app/