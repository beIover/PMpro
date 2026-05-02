import folium
from folium.plugins import MarkerCluster, HeatMap
import pandas as pd
from utils.styles import DISTRICT_COLORS

ALMATY_CENTER = [43.24, 76.93]
DARK_TILES = "CartoDB dark_matter"


def _score_color(score: float) -> str:
    if score >= 66:
        return '#10b981'
    elif score >= 33:
        return '#f59e0b'
    return '#ef4444'


def make_overview_map(master_df: pd.DataFrame) -> folium.Map:
    m = folium.Map(location=ALMATY_CENTER, zoom_start=11, tiles=DARK_TILES)
    for _, row in master_df.iterrows():
        color = DISTRICT_COLORS.get(row['district_name'], '#3b82f6')
        radius = 600 + row['composite_score'] * 5
        popup_html = f"""
        <div style="background:#111827;color:#e2e8f0;padding:12px;border-radius:8px;min-width:200px">
            <b style="color:{color};font-size:1.1em">{row['district_name']}</b><br>
            <hr style="border-color:#1e3a5f;margin:6px 0">
            🏠 Ср. цена: <b>{row['avg_price']/1e6:.1f} млн ₸</b><br>
            🌬️ PM2.5: <b>{row['pm25_avg']:.1f}</b><br>
            🚗 Аварии: <b>{int(row['accident_count'])}</b><br>
            🏫 Учр. образ.: <b>{int(row['edu_count'])}</b><br>
            <hr style="border-color:#1e3a5f;margin:6px 0">
            ⭐ Рейтинг: <b>{row['composite_score']:.1f}/100</b>
        </div>"""
        folium.Circle(
            location=[row['lat'], row['lon']],
            radius=radius,
            color=color,
            fill=True,
            fill_color=color,
            fill_opacity=0.35,
            weight=2,
            tooltip=row['district_name'],
            popup=folium.Popup(popup_html, max_width=250),
        ).add_to(m)
        folium.Marker(
            location=[row['lat'], row['lon']],
            icon=folium.DivIcon(
                html=f'<div style="color:{color};font-weight:700;font-size:11px;white-space:nowrap;text-shadow:1px 1px 2px #000">{row["district_name"]}</div>',
                icon_size=(120, 20),
                icon_anchor=(60, 10),
            )
        ).add_to(m)
    return m


def make_air_heatmap(air_df: pd.DataFrame) -> folium.Map:
    from utils.data_loader import DISTRICT_COORDS
    m = folium.Map(location=ALMATY_CENTER, zoom_start=11, tiles=DARK_TILES)
    agg = air_df.groupby('district').agg(pm25_avg=('pm25_avg', 'mean')).reset_index()
    heat_data = []
    for _, row in agg.iterrows():
        coords = DISTRICT_COORDS.get(row['district'], ALMATY_CENTER)
        for _ in range(int(row['pm25_avg'] * 3)):
            import numpy as np
            heat_data.append([
                coords[0] + np.random.uniform(-0.02, 0.02),
                coords[1] + np.random.uniform(-0.02, 0.02),
                row['pm25_avg'],
            ])
    HeatMap(heat_data, radius=25, blur=20, gradient={0.4: '#10b981', 0.65: '#f59e0b', 1: '#ef4444'}).add_to(m)
    return m


def make_infrastructure_map(hospitals_df, edu_df, unis_df,
                             show_hospitals=True, show_schools=True,
                             show_kindergartens=True, show_unis=True) -> folium.Map:
    m = folium.Map(location=ALMATY_CENTER, zoom_start=11, tiles=DARK_TILES)
    if show_hospitals:
        cluster = MarkerCluster(name="Больницы").add_to(m)
        for _, row in hospitals_df.iterrows():
            folium.CircleMarker(
                location=[row['lat'], row['lon']],
                radius=7, color='#ef4444', fill=True, fill_opacity=0.8,
                popup=folium.Popup(f"<b style='color:#ef4444'>🏥 {row['Name']}</b><br>{row['Address']}", max_width=200),
                tooltip=f"🏥 {row['Name']}"
            ).add_to(cluster)
    if show_schools or show_kindergartens:
        schools = edu_df[edu_df['Type'] == 'школа'] if show_schools else edu_df.iloc[0:0]
        kinders = edu_df[edu_df['Type'] == 'садик'] if show_kindergartens else edu_df.iloc[0:0]
        if show_schools:
            sc = MarkerCluster(name="Школы").add_to(m)
            for _, row in schools.iterrows():
                folium.CircleMarker(
                    location=[row['lat'], row['lon']],
                    radius=6, color='#3b82f6', fill=True, fill_opacity=0.8,
                    popup=folium.Popup(f"<b style='color:#3b82f6'>🏫 {row['Name']}</b><br>{row['Address']}", max_width=200),
                    tooltip=f"🏫 {row['Name']}"
                ).add_to(sc)
        if show_kindergartens:
            kc = MarkerCluster(name="Детсады").add_to(m)
            for _, row in kinders.iterrows():
                folium.CircleMarker(
                    location=[row['lat'], row['lon']],
                    radius=6, color='#10b981', fill=True, fill_opacity=0.8,
                    popup=folium.Popup(f"<b style='color:#10b981'>🧒 {row['Name']}</b><br>{row['Address']}", max_width=200),
                    tooltip=f"🧒 {row['Name']}"
                ).add_to(kc)
    if show_unis:
        uc = MarkerCluster(name="ВУЗы").add_to(m)
        for _, row in unis_df.iterrows():
            folium.CircleMarker(
                location=[row['lat'], row['lon']],
                radius=8, color='#8b5cf6', fill=True, fill_opacity=0.8,
                popup=folium.Popup(f"<b style='color:#8b5cf6'>🎓 {row['Name']}</b><br>{row['Address']}", max_width=200),
                tooltip=f"🎓 {row['Name']}"
            ).add_to(uc)
    folium.LayerControl().add_to(m)
    return m


def make_housing_map(housing_df: pd.DataFrame, n_sample: int = 300) -> folium.Map:
    from utils.data_loader import DISTRICT_COORDS
    from utils.styles import DISTRICT_COLORS
    m = folium.Map(location=ALMATY_CENTER, zoom_start=11, tiles=DARK_TILES)
    sample = housing_df.sample(min(n_sample, len(housing_df)), random_state=42)
    for _, row in sample.iterrows():
        base_coords = DISTRICT_COORDS.get(row['district'], ALMATY_CENTER)
        import numpy as np
        lat = base_coords[0] + np.random.uniform(-0.03, 0.03)
        lon = base_coords[1] + np.random.uniform(-0.03, 0.03)
        color = DISTRICT_COLORS.get(row['district'], '#3b82f6')
        popup_html = f"""
        <div style="background:#111827;color:#e2e8f0;padding:10px;border-radius:8px;min-width:180px">
            <b style="color:{color}">{row['Title']}</b><br>
            💰 {row['price_num']/1e6:.1f} млн ₸<br>
            📐 {row['area']:.0f} м² | Этаж {row['floor']}/{row['total_floors']}<br>
            📍 {row['district']} р-н<br>
            <a href="{row['Link']}" target="_blank" style="color:#3b82f6">Открыть объявление →</a>
        </div>"""
        folium.CircleMarker(
            location=[lat, lon],
            radius=5, color=color, fill=True, fill_opacity=0.7,
            popup=folium.Popup(popup_html, max_width=220),
            tooltip=f"{row['price_num']/1e6:.1f} млн ₸",
        ).add_to(m)
    return m
