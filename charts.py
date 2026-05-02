import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from utils.styles import DISTRICT_COLORS, PLOTLY_LAYOUT


def _layout(**kwargs):
    d = dict(**PLOTLY_LAYOUT)
    d.update(kwargs)
    return d


def radar_chart(master_df: pd.DataFrame) -> go.Figure:
    categories = ['Доступность', 'Воздух', 'Безопасность', 'Инфраструктура']
    cols = ['affordability_score', 'air_score', 'safety_score', 'infra_score']
    fig = go.Figure()
    for _, row in master_df.iterrows():
        vals = [row[c] for c in cols]
        vals += vals[:1]
        color = DISTRICT_COLORS.get(row['district_name'], '#3b82f6')
        fig.add_trace(go.Scatterpolar(
            r=vals,
            theta=categories + [categories[0]],
            fill='toself',
            name=row['district_name'],
            line=dict(color=color, width=2),
            fillcolor=f"rgba({int(color[1:3],16)},{int(color[3:5],16)},{int(color[5:7],16)},0.15)",
        ))
    fig.update_layout(
        **_layout(
            polar=dict(
                radialaxis=dict(visible=True, range=[0, 100], color='#64748b', gridcolor='#1e3a5f'),
                angularaxis=dict(color='#64748b', gridcolor='#1e3a5f'),
                bgcolor='rgba(0,0,0,0)',
            ),
            legend=dict(font=dict(color='#e2e8f0'), bgcolor='rgba(0,0,0,0)'),
            height=480,
            title=dict(text='Сравнение районов по 4 критериям', font=dict(color='#e2e8f0', size=16)),
        )
    )
    return fig


def composite_bar(master_df: pd.DataFrame, score_col: str = 'composite_score') -> go.Figure:
    df = master_df.sort_values(score_col, ascending=True)
    colors = [DISTRICT_COLORS.get(d, '#3b82f6') for d in df['district_name']]
    fig = go.Figure(go.Bar(
        x=df[score_col],
        y=df['district_name'],
        orientation='h',
        marker_color=colors,
        text=df[score_col].round(1).astype(str),
        textposition='outside',
        textfont=dict(color='#e2e8f0'),
    ))
    fig.update_layout(**_layout(
        xaxis=dict(range=[0, 110], gridcolor='#1e3a5f', color='#64748b'),
        yaxis=dict(color='#e2e8f0'),
        height=380,
        margin=dict(l=140, r=60, t=30, b=30),
        title=dict(text='Итоговый рейтинг районов', font=dict(color='#e2e8f0', size=14)),
    ))
    return fig


def air_timeseries(air_df: pd.DataFrame, districts: list) -> go.Figure:
    fig = go.Figure()
    filtered = air_df[air_df['district'].isin(districts)]
    weekly = filtered.groupby(['district', 'week', 'year']).agg(pm25=('pm25_avg', 'mean')).reset_index()
    weekly['period'] = weekly['year'].astype(str) + '-W' + weekly['week'].astype(str).str.zfill(2)
    for d in districts:
        sub = weekly[weekly['district'] == d].sort_values('period')
        color = DISTRICT_COLORS.get(d, '#3b82f6')
        fig.add_trace(go.Scatter(
            x=sub['period'], y=sub['pm25'],
            name=d, mode='lines+markers',
            line=dict(color=color, width=2),
            marker=dict(size=5),
        ))
    fig.add_hline(y=5, line_dash='dash', line_color='#ef4444',
                  annotation_text='WHO 5 мкг/м³', annotation_font_color='#ef4444')
    fig.update_layout(**_layout(
        height=400,
        xaxis=dict(color='#64748b', gridcolor='#1e3a5f', title='Неделя'),
        yaxis=dict(color='#64748b', gridcolor='#1e3a5f', title='PM2.5 мкг/м³'),
        legend=dict(font=dict(color='#e2e8f0'), bgcolor='rgba(0,0,0,0)'),
        title=dict(text='PM2.5 по неделям', font=dict(color='#e2e8f0', size=14)),
    ))
    return fig


def air_grouped_bar(air_df: pd.DataFrame, districts: list) -> go.Figure:
    agg = air_df[air_df['district'].isin(districts)].groupby('district').agg(
        pm25_avg=('pm25_avg', 'mean'), pm10_avg=('pm10_avg', 'mean')).reset_index()
    fig = go.Figure()
    fig.add_trace(go.Bar(x=agg['district'], y=agg['pm25_avg'], name='PM2.5',
        marker_color='#3b82f6', text=agg['pm25_avg'].round(1), textposition='outside'))
    fig.add_trace(go.Bar(x=agg['district'], y=agg['pm10_avg'], name='PM10',
        marker_color='#8b5cf6', text=agg['pm10_avg'].round(1), textposition='outside'))
    fig.update_layout(**_layout(
        barmode='group', height=380,
        xaxis=dict(color='#e2e8f0'),
        yaxis=dict(color='#64748b', gridcolor='#1e3a5f', title='мкг/м³'),
        legend=dict(font=dict(color='#e2e8f0'), bgcolor='rgba(0,0,0,0)'),
        title=dict(text='PM2.5 vs PM10 по районам', font=dict(color='#e2e8f0', size=14)),
    ))
    return fig


def accident_trend(acc_df: pd.DataFrame) -> go.Figure:
    trend = acc_df.groupby('year').size().reset_index(name='count')
    fig = go.Figure(go.Scatter(
        x=trend['year'], y=trend['count'],
        fill='tozeroy', line=dict(color='#ef4444', width=2),
        fillcolor='rgba(239,68,68,0.15)',
        mode='lines+markers', marker=dict(color='#ef4444', size=7),
    ))
    fig.update_layout(**_layout(
        height=340,
        xaxis=dict(color='#e2e8f0', title='Год'),
        yaxis=dict(color='#64748b', gridcolor='#1e3a5f', title='Кол-во аварий'),
        title=dict(text='Динамика ДТП по годам', font=dict(color='#e2e8f0', size=14)),
    ))
    return fig


def accident_by_district(acc_df: pd.DataFrame) -> go.Figure:
    agg = acc_df[acc_df['district_name'] != 'Прочие'].groupby('district_name').size().reset_index(name='count')
    agg = agg.sort_values('count', ascending=False)
    colors = [DISTRICT_COLORS.get(d, '#64748b') for d in agg['district_name']]
    fig = go.Figure(go.Bar(
        x=agg['district_name'], y=agg['count'],
        marker_color=colors,
        text=agg['count'], textposition='outside', textfont=dict(color='#e2e8f0'),
    ))
    fig.update_layout(**_layout(
        height=360,
        xaxis=dict(color='#e2e8f0', title='Район'),
        yaxis=dict(color='#64748b', gridcolor='#1e3a5f', title='Кол-во ДТП'),
        title=dict(text='ДТП по районам', font=dict(color='#e2e8f0', size=14)),
    ))
    return fig


def accident_sunburst(acc_df: pd.DataFrame) -> go.Figure:
    type_map = {1:'Столкновение', 2:'Наезд на пешехода', 3:'Опрокидывание',
                4:'Наезд на препятствие', 5:'Прочие', 6:'Наезд на велосипед',
                7:'Выезд за пределы', 8:'Падение пассажира', 9:'Другое', 10:'Иное'}
    weather_map = {1:'Ясно', 2:'Облачно', 3:'Дождь', 4:'Снег', 5:'Туман', 0:'Неизвестно'}
    road_map = {1:'Сухое', 2:'Влажное', 3:'Мокрое', 4:'Лёд/снег', 0:'Неизвестно'}
    df = acc_df.copy()
    df['type_label'] = df['Accident_Type'].map(type_map).fillna('Прочие')
    df['weather_label'] = df['Weather_Conditions'].map(weather_map).fillna('Неизвестно')
    agg = df.groupby(['type_label', 'weather_label']).size().reset_index(name='count')
    fig = px.sunburst(agg, path=['type_label', 'weather_label'], values='count',
                      color='type_label', color_discrete_map=DISTRICT_COLORS)
    fig.update_layout(**_layout(height=450,
        title=dict(text='Типы ДТП → Условия', font=dict(color='#e2e8f0', size=14))))
    return fig


def housing_boxplot(housing_df: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    for d in housing_df['district'].unique():
        sub = housing_df[housing_df['district'] == d]
        color = DISTRICT_COLORS.get(d, '#3b82f6')
        fig.add_trace(go.Box(
            y=sub['price_num'] / 1e6,
            name=d, marker_color=color, line_color=color,
            boxpoints=False,
        ))
    fig.update_layout(**_layout(
        height=420,
        yaxis=dict(title='Цена, млн ₸', color='#64748b', gridcolor='#1e3a5f'),
        xaxis=dict(color='#e2e8f0'),
        legend=dict(font=dict(color='#e2e8f0'), bgcolor='rgba(0,0,0,0)'),
        title=dict(text='Распределение цен по районам', font=dict(color='#e2e8f0', size=14)),
    ))
    return fig


def housing_scatter(housing_df: pd.DataFrame) -> go.Figure:
    fig = px.scatter(
        housing_df.sample(min(1000, len(housing_df)), random_state=42),
        x='area', y='price_num',
        color='district', size='floor',
        color_discrete_map=DISTRICT_COLORS,
        hover_data=['rooms', 'district'],
        labels={'area': 'Площадь, м²', 'price_num': 'Цена, ₸'},

    )
    fig.update_layout(**_layout(
        height=420,
        xaxis=dict(color='#64748b', gridcolor='#1e3a5f'),
        yaxis=dict(color='#64748b', gridcolor='#1e3a5f'),
        legend=dict(font=dict(color='#e2e8f0'), bgcolor='rgba(0,0,0,0)'),
        title=dict(text='Цена vs Площадь', font=dict(color='#e2e8f0', size=14)),
    ))
    return fig


def housing_heatmap(housing_df: pd.DataFrame) -> go.Figure:
    pivot = housing_df.pivot_table(
        values='price_num', index='district', columns='rooms', aggfunc='mean')
    pivot = pivot / 1e6
    fig = go.Figure(go.Heatmap(
        z=pivot.values, x=[f"{c}-комн." for c in pivot.columns],
        y=pivot.index, colorscale='Blues',
        text=pivot.values.round(1),
        texttemplate="%{text}",
        colorbar=dict(title=dict(text='млн ₸', font=dict(color='#e2e8f0')), tickfont=dict(color='#e2e8f0')),
    ))
    fig.update_layout(**_layout(
        height=380,
        xaxis=dict(color='#e2e8f0'),
        yaxis=dict(color='#e2e8f0'),
        title=dict(text='Средняя цена: район × кол-во комнат (млн ₸)', font=dict(color='#e2e8f0', size=14)),
    ))
    return fig


def feature_importance_chart(importance: dict, title: str = 'Важность признаков') -> go.Figure:
    items = sorted(importance.items(), key=lambda x: x[1])
    labels = {'rooms': 'Комнаты', 'area': 'Площадь', 'floor': 'Этаж',
               'total_floors': 'Этажность', 'district_enc': 'Район',
               'Accident_Type': 'Тип ДТП', 'Lighting_Conditions': 'Освещение',
               'Weather_Conditions': 'Погода', 'Speed_Limit': 'Скорость',
               'Road_Surface_Condition': 'Покрытие', 'Street_Lighting_Night': 'Уличное освещение',
               'Fault_Person_Gender': 'Пол виновного'}
    x_vals = [v for _, v in items]
    y_vals = [labels.get(k, k) for k, _ in items]
    fig = go.Figure(go.Bar(
        x=x_vals, y=y_vals, orientation='h',
        marker=dict(color=x_vals, colorscale='Blues'),
        text=[f"{v:.3f}" for v in x_vals], textposition='outside',
        textfont=dict(color='#e2e8f0'),
    ))
    fig.update_layout(**_layout(
        height=max(300, len(items)*40),
        xaxis=dict(color='#64748b', gridcolor='#1e3a5f', title='Важность'),
        yaxis=dict(color='#e2e8f0'),
        title=dict(text=title, font=dict(color='#e2e8f0', size=14)),
        margin=dict(l=160, r=80, t=50, b=30),
    ))
    return fig


def severity_gauge(prob: float) -> go.Figure:
    color = '#10b981' if prob < 0.33 else '#f59e0b' if prob < 0.66 else '#ef4444'
    fig = go.Figure(go.Indicator(
        mode='gauge+number+delta',
        value=prob * 100,
        number=dict(suffix='%', font=dict(color='#e2e8f0', size=36)),
        gauge=dict(
            axis=dict(range=[0, 100], tickcolor='#64748b', tickfont=dict(color='#64748b')),
            bar=dict(color=color),
            bgcolor='rgba(0,0,0,0)',
            steps=[
                dict(range=[0, 33], color='rgba(16,185,129,0.1)'),
                dict(range=[33, 66], color='rgba(245,158,11,0.1)'),
                dict(range=[66, 100], color='rgba(239,68,68,0.1)'),
            ],
            threshold=dict(line=dict(color='#ef4444', width=3), thickness=0.75, value=66),
        ),
        title=dict(text='Вероятность тяжёлого ДТП', font=dict(color='#e2e8f0', size=14)),
    ))
    fig.update_layout(**_layout(height=300, margin=dict(l=20, r=20, t=60, b=20)))
    return fig


def cluster_scatter(master_df: pd.DataFrame, cluster_names: list) -> go.Figure:
    cluster_colors = {'Премиум': '#10b981', 'Сбалансированный': '#f59e0b', 'Доступный': '#ef4444'}
    df = master_df.copy()
    df['cluster'] = cluster_names
    fig = go.Figure()
    for cl in df['cluster'].unique():
        sub = df[df['cluster'] == cl]
        color = cluster_colors.get(cl, '#3b82f6')
        fig.add_trace(go.Scatter(
            x=sub['affordability_score'], y=sub['safety_score'],
            mode='markers+text', name=cl,
            marker=dict(size=16, color=color, opacity=0.9),
            text=sub['district_name'],
            textposition='top center',
            textfont=dict(color='#e2e8f0', size=11),
        ))
    fig.update_layout(**_layout(
        height=420,
        xaxis=dict(title='Доступность', color='#64748b', gridcolor='#1e3a5f'),
        yaxis=dict(title='Безопасность', color='#64748b', gridcolor='#1e3a5f'),
        legend=dict(font=dict(color='#e2e8f0'), bgcolor='rgba(0,0,0,0)'),
        title=dict(text='Кластеризация районов', font=dict(color='#e2e8f0', size=14)),
    ))
    return fig


def infra_bar(edu_df, hospitals_df, unis_df) -> go.Figure:
    edu_counts = edu_df.groupby(['District', 'Type']).size().reset_index(name='count')
    fig = go.Figure()
    for type_name, color in [('школа', '#3b82f6'), ('садик', '#10b981')]:
        sub = edu_counts[edu_counts['Type'] == type_name]
        fig.add_trace(go.Bar(x=sub['District'], y=sub['count'], name=type_name, marker_color=color))
    hosp_counts = hospitals_df.copy()
    hosp_counts['District'] = 'Все районы'
    fig.update_layout(**_layout(
        barmode='stack', height=380,
        xaxis=dict(color='#e2e8f0'),
        yaxis=dict(color='#64748b', gridcolor='#1e3a5f', title='Кол-во'),
        legend=dict(font=dict(color='#e2e8f0'), bgcolor='rgba(0,0,0,0)'),
        title=dict(text='Объекты образования по районам', font=dict(color='#e2e8f0', size=14)),
    ))
    return fig
