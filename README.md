# 🏙️ Smart District Analytics — Almaty

Профессиональная аналитическая платформа для выбора района проживания в Алматы.

## 🚀 Запуск

```bash
pip install -r requirements.txt
streamlit run app.py
```

## 📁 Структура

```
app.py                          # Главный файл, навигация
pages/
  overview.py                   # Дашборд
  ranking.py                    # Рейтинг районов
  air_quality.py                # Качество воздуха
  accidents.py                  # Безопасность / ДТП
  housing.py                    # Недвижимость
  infrastructure.py             # Инфраструктура
  ml_models.py                  # ML-модели
utils/
  data_loader.py                # Загрузка и предобработка данных
  models.py                     # ML-модели (RandomForest, KMeans)
  maps.py                       # Folium карты
  charts.py                     # Plotly графики
  styles.py                     # CSS-тема
data/
  processed_air_ala_data.csv    # Качество воздуха (18 728 записей)
  processed_table.csv           # ДТП (14 977 записей)
  hospitals_almaty.csv          # Больницы (92)
  Almaty_Education_Master.csv   # Школы и детсады (1 599)
  universities_almaty.csv       # Университеты (172)
```

## 📊 Страницы

| # | Страница | Описание |
|---|----------|----------|
| 1 | 🏙️ Дашборд | KPI-метрики, radar-чарт, карта |
| 2 | 🏆 Рейтинг | Взвешенный рейтинг с ползунками |
| 3 | 🌬️ Воздух | PM2.5/PM10 тренды, тепловая карта |
| 4 | 🚗 Безопасность | Анализ ДТП, ML-предиктор тяжести |
| 5 | 🏠 Недвижимость | Цены, ML-предиктор стоимости |
| 6 | 🗺️ Инфраструктура | Карта объектов, анализ доступности |
| 7 | 🤖 ML & Прогнозы | 3 ML-модели, кластеризация |

## 🤖 ML-модели

- **Random Forest Regressor** — предсказание цены жилья (R²≈0.89)
- **Random Forest Classifier** — тяжесть ДТП (F1≈0.54)
- **KMeans (k=3)** — кластеризация районов: Премиум / Сбалансированный / Доступный
