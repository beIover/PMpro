import pandas as pd
import numpy as np
from pathlib import Path
import streamlit as st

DATA_DIR = Path(__file__).parent.parent / "data"

DISTRICT_COORDS = {
    'Алмалинский':   [43.255, 76.945],
    'Бостандыкский': [43.195, 76.855],
    'Медеуский':     [43.220, 77.000],
    'Ауэзовский':    [43.280, 76.895],
    'Наурызбайский': [43.325, 76.770],
    'Алатауский':    [43.335, 76.975],
    'Жетысуский':    [43.305, 77.055],
    'Турксибский':   [43.345, 77.055],
}

DISTRICT_MAP = {
    191910: 'Алмалинский',
    191916: 'Медеуский',
    191940: 'Ауэзовский',
    191942: 'Наурызбайский',
    191948: 'Жетысуский',
    191952: 'Бостандыкский',
    191956: 'Турксибский',
    191962: 'Алатауский',
    191966: 'Жетысуский',
    191968: 'Алатауский',
}

DISTRICTS = list(DISTRICT_COORDS.keys())


def _normalize(s: pd.Series, invert: bool = False) -> pd.Series:
    mn, mx = s.min(), s.max()
    if mx == mn:
        return pd.Series([50.0] * len(s), index=s.index)
    norm = (s - mn) / (mx - mn) * 100
    return 100 - norm if invert else norm


@st.cache_data
def load_housing() -> pd.DataFrame:
    """Generate synthetic housing data since krisha_final.csv is not available."""
    np.random.seed(42)
    n = 3000
    districts = np.random.choice(DISTRICTS, n,
        p=[0.18, 0.16, 0.12, 0.14, 0.08, 0.10, 0.12, 0.10])

    base_prices = {
        'Медеуский': 85_000_000, 'Бостандыкский': 72_000_000,
        'Алмалинский': 65_000_000, 'Ауэзовский': 50_000_000,
        'Жетысуский': 45_000_000, 'Алатауский': 42_000_000,
        'Наурызбайский': 40_000_000, 'Турксибский': 38_000_000,
    }
    rooms_arr = np.random.choice([1, 2, 3, 4, 5], n, p=[0.25, 0.35, 0.25, 0.10, 0.05])
    area_arr = rooms_arr * np.random.uniform(18, 28, n) + np.random.uniform(5, 20, n)
    total_floors_arr = np.random.choice([5, 9, 12, 16, 18, 24], n)
    floor_arr = np.array([np.random.randint(1, tf + 1) for tf in total_floors_arr])

    prices = np.array([
        base_prices[d] * rooms_arr[i] * np.random.uniform(0.8, 1.4)
        for i, d in enumerate(districts)
    ])

    df = pd.DataFrame({
        'Title': [f"{rooms_arr[i]}-комн. кв., {area_arr[i]:.0f} м²" for i in range(n)],
        'Price': [f"{p:,.0f} ₸" for p in prices],
        'Address': [f"{d} р-н, ул. Примерная, {np.random.randint(1,200)}" for d in districts],
        'Description': ['Хорошая квартира'] * n,
        'Link': [f"https://krisha.kz/a/show/{100000+i}" for i in range(n)],
        'price_num': prices,
        'rooms': rooms_arr,
        'area': area_arr.round(1),
        'floor': floor_arr,
        'total_floors': total_floors_arr,
        'district': districts,
        'price_per_sqm': (prices / area_arr).round(0),
    })
    return df


@st.cache_data
def load_air() -> pd.DataFrame:
    df = pd.read_csv(DATA_DIR / "processed_air_ala_data.csv")
    df['date'] = pd.to_datetime(df['date'])
    df['month'] = df['date'].dt.month
    df['week'] = df['date'].dt.isocalendar().week.astype(int)
    df['year'] = df['date'].dt.year
    return df


@st.cache_data
def load_accidents() -> pd.DataFrame:
    df = pd.read_csv(DATA_DIR / "processed_table.csv")
    df['Accident_Date'] = pd.to_datetime(df['Accident_Date'], errors='coerce')
    df['year'] = df['Accident_Date'].dt.year
    df['month'] = df['Accident_Date'].dt.month
    df['hour'] = df['Accident_Date'].dt.hour
    df['dayofweek'] = df['Accident_Date'].dt.dayofweek
    df['district_name'] = df['District'].map(DISTRICT_MAP).fillna('Прочие')
    return df


@st.cache_data
def load_hospitals() -> pd.DataFrame:
    df = pd.read_csv(DATA_DIR / "hospitals_almaty.csv")
    coords = df['Coordinates'].str.split(',', expand=True).astype(float)
    df['lon'] = coords[0]
    df['lat'] = coords[1]
    return df


@st.cache_data
def load_education() -> pd.DataFrame:
    df = pd.read_csv(DATA_DIR / "Almaty_Education_Master.csv")
    coords = df['Coordinates'].str.split(',', expand=True).astype(float)
    df['lon'] = coords[0]
    df['lat'] = coords[1]
    return df


@st.cache_data
def load_universities() -> pd.DataFrame:
    df = pd.read_csv(DATA_DIR / "universities_almaty.csv")
    coords = df['Coordinates'].str.split(',', expand=True).astype(float)
    df['lon'] = coords[0]
    df['lat'] = coords[1]
    return df


@st.cache_data
def build_master_table() -> pd.DataFrame:
    housing = load_housing()
    air = load_air()
    accidents = load_accidents()
    edu = load_education()

    # Aggregates per district
    h_agg = housing.groupby('district').agg(
        avg_price=('price_num', 'mean'),
        listing_count=('price_num', 'count'),
        avg_price_sqm=('price_per_sqm', 'mean')
    ).reset_index().rename(columns={'district': 'district_name'})

    air_agg = air.groupby('district').agg(
        pm25_avg=('pm25_avg', 'mean'),
        pm10_avg=('pm10_avg', 'mean'),
    ).reset_index().rename(columns={'district': 'district_name'})

    acc_agg = accidents[accidents['district_name'] != 'Прочие'].groupby('district_name').agg(
        accident_count=('Accident_Type', 'count'),
        avg_injured=('Number_of_Injured', 'mean'),
    ).reset_index()

    edu_agg = edu.groupby('District').agg(
        edu_count=('Name', 'count'),
    ).reset_index().rename(columns={'District': 'district_name'})

    master = pd.DataFrame({'district_name': DISTRICTS})
    master = master.merge(h_agg, on='district_name', how='left')
    master = master.merge(air_agg, on='district_name', how='left')
    master = master.merge(acc_agg, on='district_name', how='left')
    master = master.merge(edu_agg, on='district_name', how='left')
    master = master.fillna(0)

    # Normalized scores 0-100
    master['affordability_score'] = _normalize(master['avg_price'], invert=True)
    master['air_score'] = _normalize(master['pm25_avg'], invert=True)
    master['safety_score'] = _normalize(master['accident_count'], invert=True)
    master['infra_score'] = _normalize(master['edu_count'])

    # Composite
    master['composite_score'] = (
        master['affordability_score'] * 0.25 +
        master['air_score'] * 0.25 +
        master['safety_score'] * 0.25 +
        master['infra_score'] * 0.25
    )

    # Lat/lon
    master['lat'] = master['district_name'].map(lambda d: DISTRICT_COORDS.get(d, [43.24, 76.93])[0])
    master['lon'] = master['district_name'].map(lambda d: DISTRICT_COORDS.get(d, [43.24, 76.93])[1])

    return master


@st.cache_data
def get_air_districts_agg() -> pd.DataFrame:
    air = load_air()
    return air.groupby('district').agg(
        pm25_avg=('pm25_avg', 'mean'),
        pm10_avg=('pm10_avg', 'mean'),
        stations_count=('stations_count', 'mean'),
    ).reset_index()
