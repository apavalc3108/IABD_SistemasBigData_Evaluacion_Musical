import pandas as pd
import numpy as np
import datetime
from sqlalchemy import create_engine

# ============================================================
#  IABD - Sistemas de Big Data | Evaluación Musical
#  Alumno: Adrián Bienvenido Pavón
#  Script: etl_musica.py
# ============================================================

def generar_datos_simulados(num_registros=50000):
    print(f"-> Generando {num_registros} registros históricos de música...")
    np.random.seed(42)

    generos_raw = ['rock', 'SOUL', 'R&B', 'blues', 'Salsa', None]

    subgeneros_por_genero = {
        'rock':  ['Classic Rock', 'Hard Rock', 'Progressive Rock', 'Soft Rock'],
        'SOUL':  ['Southern Soul', 'Northern Soul', 'Gospel Soul', 'Funk Soul'],
        'R&B':   ['Contemporary R&B', 'Motown Style', 'Doo-Wop', 'Urban R&B'],
        'blues': ['Delta Blues', 'Chicago Blues', 'Electric Blues', 'Texas Blues'],
        'Salsa': ['Salsa Dura', 'Salsa Romántica', 'Salsa Cubana', 'Timba'],
        None:    ['Desconocido'],
    }

    paises_generales = ['USA', 'UK', 'Spain', 'Germany', 'France', 'Australia']
    paises_salsa     = ['Puerto Rico', 'Colombia', 'Venezuela', 'Cuba', 'Mexico']
    pesos_salsa      = [0.25, 0.25, 0.20, 0.15, 0.15]

    años   = np.random.randint(1960, 1990, num_registros)
    meses  = np.random.randint(1, 13, num_registros)
    dias   = np.random.randint(1, 29, num_registros)
    fechas = [datetime.date(int(a), int(m), int(d)) for a, m, d in zip(años, meses, dias)]

    genero_col   = np.random.choice(generos_raw, num_registros, p=[0.25, 0.2, 0.2, 0.15, 0.15, 0.05])
    subgenero_col = [np.random.choice(subgeneros_por_genero[g]) for g in genero_col]

    # Salsa concentrada en Latinoamérica, resto distribuido uniformemente
    pais_col = [
        np.random.choice(paises_salsa, p=pesos_salsa) if g == 'Salsa'
        else np.random.choice(paises_generales)
        for g in genero_col
    ]

    data = {
        'fecha_registro':    fechas,
        'genero':            genero_col,
        'subgenero':         subgenero_col,
        'ventas_unidades':   np.random.randint(10, 1000, num_registros).astype(float),
        'reproducciones':    np.random.randint(100, 50000, num_registros),
        'pais_comprador':    pais_col,
        'cliente_id':        np.random.randint(1, 10000, num_registros),
        'edad_cliente':      np.random.randint(18, 70, num_registros),
        'retencion_usuario': np.random.choice([0, 1], num_registros, p=[0.4, 0.6]),
    }

    df = pd.DataFrame(data)
    df.loc[df.sample(frac=0.02).index, 'ventas_unidades'] = np.nan
    return df


def limpiar_y_transformar(df):
    print("-> [ETL] Iniciando fase de limpieza y estandarización de datos...")

    # 1. Nulos
    df['genero'] = df['genero'].fillna('Otros')
    df['ventas_unidades'] = df['ventas_unidades'].fillna(df['ventas_unidades'].median())

    # 2. Estandarización correcta de géneros (evita que R&B se convierta en R&b)
    df['genero'] = df['genero'].str.strip()
    df['genero'] = df['genero'].replace({
        'rock':  'Rock',
        'SOUL':  'Soul',
        'blues': 'Blues',
        'Salsa': 'Salsa',
        'R&B':   'R&B',
    })

    # 3. Estandarización de subgénero y país
    df['subgenero']     = df['subgenero'].str.strip().str.title()
    df['pais_comprador'] = df['pais_comprador'].str.strip()

    # 4. Fechas y columnas derivadas
    df['fecha_registro'] = pd.to_datetime(df['fecha_registro'])
    df['año']   = df['fecha_registro'].dt.year
    df['decada'] = (df['año'] // 10) * 10

    # Filtrar estrictamente décadas 60, 70 y 80
    df = df[df['decada'].isin([1960, 1970, 1980])]

    # 5. Tipos finales
    df['ventas_unidades']  = df['ventas_unidades'].astype(int)
    df['retencion_usuario'] = df['retencion_usuario'].astype(int)

    print(f"   Registros tras limpieza : {len(df)}")
    print(f"   Nulos restantes         : {df.isnull().sum().sum()}")
    print(f"\n   Distribución por género:\n{df['genero'].value_counts()}\n")
    return df


def cargar_en_postgres(df):
    print("-> [ETL] Insertando datos masivos en el contenedor PostgreSQL...")
    DATABASE_URL = "postgresql://iabd_user:iabd_pass_2026@localhost:5432/musica_historica"
    engine = create_engine(DATABASE_URL)
    df.to_sql('historico_ventas', con=engine, if_exists='replace', index=False, chunksize=5000)
    print("¡Proceso ETL completado con éxito! Datos listos para analizar en Grafana.")


if __name__ == "__main__":
    df_raw   = generar_datos_simulados(55000)
    df_clean = limpiar_y_transformar(df_raw)
    cargar_en_postgres(df_clean)