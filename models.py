import numpy as np
import pandas as pd
import streamlit as st
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_absolute_error, accuracy_score, precision_score, recall_score, f1_score
from sklearn.cluster import KMeans


@st.cache_resource
def train_price_model(housing_df: pd.DataFrame):
    df = housing_df.dropna(subset=['rooms', 'area', 'floor', 'total_floors', 'district', 'price_num']).copy()
    le = LabelEncoder()
    df['district_enc'] = le.fit_transform(df['district'])
    features = ['rooms', 'area', 'floor', 'total_floors', 'district_enc']
    X = df[features].values
    y = df['price_num'].values
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    model = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)
    metrics = {
        'r2': r2_score(y_test, y_pred),
        'mae': mean_absolute_error(y_test, y_pred),
    }
    importance = dict(zip(features, model.feature_importances_))
    return model, le, metrics, importance


def predict_price(model, le, district: str, rooms: int, area: float, floor: int, total_floors: int):
    try:
        district_enc = le.transform([district])[0]
    except Exception:
        district_enc = 0
    X = np.array([[rooms, area, floor, total_floors, district_enc]])
    trees_pred = np.array([tree.predict(X)[0] for tree in model.estimators_])
    pred = trees_pred.mean()
    std = trees_pred.std()
    return pred, std


@st.cache_resource
def train_accident_model(accidents_df: pd.DataFrame):
    cat_cols = ['Accident_Type', 'Lighting_Conditions', 'Weather_Conditions',
                'Speed_Limit', 'Road_Surface_Condition', 'Street_Lighting_Night',
                'Fault_Person_Gender']
    df = accidents_df.dropna(subset=cat_cols + ['Number_of_Injured']).copy()
    df['severe'] = (df['Number_of_Injured'] >= 2).astype(int)
    encoders = {}
    for col in cat_cols:
        le = LabelEncoder()
        df[col + '_enc'] = le.fit_transform(df[col].astype(str))
        encoders[col] = le
    feat_cols = [c + '_enc' for c in cat_cols]
    X = df[feat_cols].values
    y = df['severe'].values
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    model = RandomForestClassifier(n_estimators=100, class_weight='balanced', random_state=42, n_jobs=-1)
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)
    metrics = {
        'accuracy': accuracy_score(y_test, y_pred),
        'precision': precision_score(y_test, y_pred, zero_division=0),
        'recall': recall_score(y_test, y_pred, zero_division=0),
        'f1': f1_score(y_test, y_pred, zero_division=0),
    }
    importance = dict(zip(cat_cols, model.feature_importances_))
    return model, encoders, metrics, importance, cat_cols


def predict_accident_severity(model, encoders, cat_cols, feature_values: dict):
    enc_vals = []
    for col in cat_cols:
        le = encoders[col]
        val = str(feature_values.get(col, 0))
        try:
            enc_vals.append(le.transform([val])[0])
        except Exception:
            enc_vals.append(0)
    X = np.array([enc_vals])
    prob = model.predict_proba(X)[0]
    severe_prob = prob[1] if len(prob) > 1 else 0.0
    return severe_prob


@st.cache_resource
def train_clustering(master_df: pd.DataFrame):
    features = ['affordability_score', 'air_score', 'safety_score', 'infra_score']
    X = master_df[features].values
    km = KMeans(n_clusters=3, random_state=42, n_init=10)
    labels = km.fit_predict(X)
    # Sort clusters by mean composite score to assign meaningful names
    cluster_scores = {}
    for k in range(3):
        mask = labels == k
        cluster_scores[k] = master_df['composite_score'].values[mask].mean()
    sorted_clusters = sorted(cluster_scores, key=cluster_scores.get, reverse=True)
    label_map = {sorted_clusters[0]: 'Премиум', sorted_clusters[1]: 'Сбалансированный', sorted_clusters[2]: 'Доступный'}
    cluster_names = [label_map[l] for l in labels]
    return km, cluster_names, features
