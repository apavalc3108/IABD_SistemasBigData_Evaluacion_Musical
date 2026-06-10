# Análisis y Visualización de Tendencias Musicales Históricas

**Curso de Especialización en Inteligencia Artificial y Big Data (IABD)**  
**Módulo 5074: Sistemas de Big Data — Actividad Extraordinaria de Evaluación**  
**Alumno:** Adrián Bienvenido Pavón  
**Profesor:** Willman Acosta Lugo  
**Fecha de entrega:** 11/06/2026  

---

## Descripción del Proyecto

El departamento de Business Intelligence de una gran discográfica ha facilitado un dataset masivo (simulado) con registros históricos de ventas y reproducciones de LPs de géneros musicales (Rock, Soul, R&B, Blues y Salsa) durante las décadas de los 60, 70 y 80.

El objetivo es desplegar una infraestructura basada en contenedores Docker, procesar los datos mediante un pipeline ETL en Python y extraer valor a través de un cuadro de mandos funcional en Grafana conectado a PostgreSQL.

### Stack tecnológico

| Componente | Tecnología |
|---|---|
| Base de datos | PostgreSQL 15 |
| Herramienta BI | Grafana 10 |
| ETL | Python 3 (pandas, sqlalchemy) |
| Orquestación | Docker Compose |
| Sistema anfitrión | Windows 11 |

### Justificación de las tecnologías elegidas

**PostgreSQL 15** se ha elegido como base de datos por ser un motor relacional maduro y robusto, especialmente eficiente para consultas analíticas con agregaciones y filtros sobre grandes volúmenes de datos. Su soporte nativo de tipos de fecha y funciones como `DATE_TRUNC` lo hacen ideal para el análisis de series temporales históricas.

**Grafana 10** se ha seleccionado como herramienta BI por su integración nativa con PostgreSQL mediante consultas SQL directas, sin necesidad de capas intermedias. Permite construir dashboards interactivos con control total sobre las queries, lo que resulta óptimo para responder preguntas de negocio específicas de forma visual y clara.

**Python con pandas y sqlalchemy** es la combinación estándar del sector para pipelines ETL sobre datos estructurados. pandas permite operaciones vectorizadas de limpieza y transformación sobre datasets de decenas de miles de registros de forma eficiente, mientras que sqlalchemy proporciona una capa de abstracción robusta para la inserción masiva en PostgreSQL.

**Docker Compose** permite definir, reproducir y orquestar el entorno completo (base de datos + herramienta BI) con un único comando, garantizando que el proyecto sea ejecutable en cualquier máquina sin dependencias externas ni configuraciones manuales adicionales.

---

## Estructura del repositorio

```
IABD_SistemasBigData_Evaluacion_Musical/
├── docker-compose.yml
├── etl_musica.py
├── requirements.txt
├── README.md
└── screenshots/
    ├── docker_ps.png
    ├── grafana_connection.png
    ├── validacion_count.png
    ├── validacion_generos.png
    ├── panel1_rock_vs_soul_70s.png
    ├── panel2_fidelizacion_blues_rnb.png
    ├── panel3_distribucion_salsa.png
    └── panel_completo.png
```

---

## Fase 1 — Despliegue de la Infraestructura (RA3)

El archivo `docker-compose.yml` levanta dos servicios comunicados a través de una red interna dedicada (`iabd_network`), con volúmenes persistentes para garantizar la integridad de los datos entre reinicios.

- **PostgreSQL 15** como base de datos principal en `localhost:5432`
- **Grafana 10** como herramienta de visualización BI en `localhost:3000`
- Red interna `iabd_network` para comunicación entre contenedores
- Volúmenes persistentes `iabd_postgres_data` e `iabd_grafana_data`
- Healthcheck configurado en PostgreSQL para garantizar el arranque ordenado

### Comandos Docker

```bash
# Levantar los contenedores
docker-compose up -d

# Verificar que están corriendo
docker-compose ps

# Ver los logs en tiempo real
docker-compose logs -f

# Detener (conservando los datos)
docker-compose down

# Detener y eliminar volúmenes
docker-compose down -v
```

Estado esperado tras el arranque:

```
NAME             STATUS
iabd_postgres    Up (healthy)
iabd_grafana     Up
```

![Contenedores activos — docker compose ps](screenshots/docker_ps.png)

---

## Fase 2 — Ingesta, Procesamiento y Análisis de Datos (RA1)

El script `etl_musica.py` realiza tres fases diferenciadas:

**Generación:** 55.000 registros simulados con géneros, subgéneros, países, fechas entre 1960-1989 y métricas de ventas, reproducciones, cliente_id, edad y retención.

**Limpieza:**
- Gestión de valores nulos en `ventas_unidades` (imputación por mediana) y en `genero` (imputación con "Otros")
- Estandarización de géneros con diccionario explícito para preservar `R&B` sin deformarlo
- Normalización de fechas y extracción de columnas `año` y `decada`
- Filtrado estricto a las décadas 1960, 1970 y 1980

**Carga:** Inserción masiva en PostgreSQL mediante chunks de 5.000 registros con `if_exists='replace'`.

### Ejecución del ETL

```bash
# Instalar dependencias
pip install -r requirements.txt

# Ejecutar el script
python etl_musica.py
```

Resultado esperado en consola:

```
-> Generando 55000 registros históricos de música...
-> [ETL] Iniciando fase de limpieza y estandarización de datos...
   Registros tras limpieza : 55000
   Nulos restantes         : 0

   Distribución por género:
   Rock     13823
   Soul     11053
   R&B      11016
   Salsa     8224
   Blues     8167
   Otros     2717

-> [ETL] Insertando datos masivos en el contenedor PostgreSQL...
¡Proceso ETL completado con éxito! Datos listos para analizar en Grafana.
```

### Validación de la carga

```bash
# Verificar el total de registros cargados
docker exec -it iabd_postgres psql -U iabd_user -d musica_historica \
  -c "SELECT COUNT(*) FROM historico_ventas;"

# Verificar los géneros estandarizados
docker exec -it iabd_postgres psql -U iabd_user -d musica_historica \
  -c "SELECT DISTINCT genero FROM historico_ventas ORDER BY genero;"
```

![Validación — Total de registros cargados](screenshots/validacion_count.png)

![Validación — Géneros estandarizados](screenshots/validacion_generos.png)

---

## Fase 3 — Conexión de la Herramienta de Visualización (RA4)

Grafana se despliega en contenedor Docker y se conecta a PostgreSQL como origen de datos.

### Acceso a Grafana

Abrir el navegador en: **http://localhost:3000**

- Usuario: `admin`
- Contraseña: `admin123`

### Configuración del Data Source

Navegar a **Connections → Data sources → Add data source → PostgreSQL** y rellenar:

| Campo | Valor |
|---|---|
| Host URL | `postgres:5432` |
| Database name | `musica_historica` |
| Username | `iabd_user` |
| Password | `iabd_pass_2026` |
| TLS/SSL Mode | `disable` |

> El host es `postgres` (nombre del contenedor en la red Docker interna `iabd_network`), no `localhost`.

Pulsar **Save & test** — debe aparecer **Database Connection OK**.

![Grafana — Database Connection OK](screenshots/grafana_connection.png)

---

## Fase 4 — Cuadro de Mandos (RA2)

Dashboard creado en Grafana con tres paneles que responden a las preguntas de negocio de la discográfica. La variable `retencion_usuario` es binaria (0 = no fidelizado, 1 = fidelizado); el AVG multiplicado por 100 expresa el porcentaje de compradores recurrentes.

---

### Pregunta 1: Evolución comparativa de ventas del Rock frente al Soul en los años 70

**Tipo de gráfico:** Time series  
**Query SQL:**

```sql
SELECT
  DATE_TRUNC('year', fecha_registro) AS "time",
  SUM(CASE WHEN genero = 'Rock' THEN ventas_unidades ELSE 0 END) AS "Rock",
  SUM(CASE WHEN genero = 'Soul' THEN ventas_unidades ELSE 0 END) AS "Soul"
FROM historico_ventas
WHERE decada = 1970
GROUP BY DATE_TRUNC('year', fecha_registro)
ORDER BY "time"
```

![Evolución Rock vs Soul — Década de los 70](screenshots/panel1_rock_vs_soul_70s.png)

**Conclusión:** El Rock mantiene ventas superiores al Soul durante toda la década de los 70, con picos destacados en 1972 y 1978. El Soul muestra una tendencia más estable pero consistentemente inferior, lo que refleja el auge del Rock Progresivo y Hard Rock frente al declive gradual del Soul clásico en ese período.

---

### Pregunta 2: Subgénero con mayor índice de fidelización en Blues y R&B

**Tipo de gráfico:** Bar chart  
**Query SQL:**

```sql
SELECT
  subgenero AS "Subgénero",
  ROUND(AVG(retencion_usuario) * 100, 2) AS "% Fidelización"
FROM historico_ventas
WHERE genero IN ('Blues', 'R&B')
GROUP BY subgenero
ORDER BY "% Fidelización" DESC
```

![Fidelización por subgénero — Blues y R&B](screenshots/panel2_fidelizacion_blues_rnb.png)

**Conclusión:** Doo-Wop (R&B) encabeza el ranking de fidelización, seguido de Electric Blues y Motown Style. Estos subgéneros cuentan con comunidades de compradores muy leales, lo que los convierte en los segmentos de mayor valor para estrategias de retención de la discográfica.

---

### Pregunta 3: Distribución geográfica de las ventas del género Salsa

**Tipo de gráfico:** Bar chart  
**Query SQL:**

```sql
SELECT
  pais_comprador AS "País",
  SUM(ventas_unidades) AS "Ventas"
FROM historico_ventas
WHERE genero = 'Salsa'
GROUP BY pais_comprador
ORDER BY "Ventas" DESC
```

![Distribución geográfica de la Salsa](screenshots/panel3_distribucion_salsa.png)

**Conclusión:** Puerto Rico y Colombia concentran las mayores ventas de Salsa, seguidos de Venezuela, Cuba y México. La distribución confirma que el mercado latinoamericano y caribeño es el núcleo de consumo de este género, lo que orienta la estrategia comercial hacia esas regiones.

---

### Dashboard completo

Vista del cuadro de mandos con los tres paneles respondiendo simultáneamente a las preguntas de negocio:

![Dashboard completo — Análisis Musical Histórico IABD](screenshots/panel_completo.png)

---

*Curso de Especialización en IA y Big Data — Campus Cámara Comercio Sevilla*

---

## Cumplimiento de Resultados de Aprendizaje

Cada fase del proyecto se corresponde directamente con un Resultado de Aprendizaje evaluado:

| RA | Fase | Criterio | Evidencia |
|---|---|---|---|
| **RA3** | Fase 1 | Configuración del docker-compose.yml con servicios, volúmenes, persistencia y redes | Archivo `docker-compose.yml` con red `iabd_network`, volúmenes nombrados y healthcheck en PostgreSQL |
| **RA1** | Fase 2 | Código limpio y eficiente en procesamiento, limpieza y carga masiva | Script `etl_musica.py` con gestión de nulos, estandarización de géneros, normalización de fechas e inserción por chunks |
| **RA4** | Fase 3 | Despliegue correcto de la herramienta BI y conexión exitosa al origen de datos | Grafana 10 desplegado en contenedor y conectado a PostgreSQL mediante Data Source verificado |
| **RA2** | Fase 4 | Diseño del dashboard, elección de gráficos y respuesta a las 3 preguntas de negocio | Dashboard con Time series (Rock vs Soul), Bar chart (fidelización Blues/R&B) y Bar chart (distribución Salsa) |

### Objetivo general cumplido

Se ha desplegado una infraestructura completa de Business Intelligence basada en contenedores Docker, capaz de ingestar, procesar y visualizar 55.000 registros históricos de ventas musicales. El sistema responde de forma acertada a las tres preguntas de negocio planteadas por la discográfica, demostrando dominio del ciclo completo de datos: desde el almacenamiento hasta la explotación visual, pasando por un pipeline ETL robusto y reproducible.