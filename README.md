# SurveyToGo Dashboard & Data Pipeline

Este repositorio contiene la solución completa para descargar de forma automatizada los datos de entrevistas desde la API REST de **SurveyToGo (Dooblo)**, realizar la tabulación y estructuración de las respuestas (incluyendo preguntas de grilla/matrices), y visualizarlos en un dashboard interactivo de alto rendimiento.

## 🚀 Características
- **Descarga Automatizada**: Script robusto en Python que se conecta a la API de SurveyToGo (`https://api.dooblo.net/newapi`) y descarga todas las entrevistas completadas en formato XML.
- **Tabulador Avanzado**: Procesa las respuestas, mapea los códigos numéricos con sus textos descriptivos correspondientes (utilizando el diseño del cuestionario), y genera salidas tabuladas en **Excel (XLSX)** y **CSV** con estructura de doble columna (`_Code` y `_Text`).
- **Dashboard Interactivo**: Aplicación web desarrollada con tecnología moderna (HTML5, Vanilla CSS, JS interactivo) con estética premium (modo oscuro, efectos translúcidos/glassmorphism) que visualiza indicadores clave:
  - Intención de voto
  - Rechazo electoral
  - Medios de comunicación preferidos
  - Conocimiento y opinión de candidatos
- **Servidor Integrado**: Pequeño servidor web de desarrollo en Python para alojar localmente el dashboard de manera inmediata.

---

## 📁 Estructura del Proyecto

* **`conexion_s2t.py`**: Utilidad interactiva en consola para verificar credenciales con la API, consultar saldo de créditos, ver almacenamiento y listar encuestas activas.
* **`cuestionario_parser.py`**: Analizador XML que extrae las preguntas, opciones de respuesta y estructuras de grillas del archivo del cuestionario original, guardando el mapa en `cuestionario.json`.
* **`descargar_y_tabular.py`**: El script principal de procesamiento de datos. Descarga entrevistas de la API, ejecuta la lógica de cruce de datos con `cuestionario.json`, y genera `encuestas_tabuladas.xlsx` y `encuestas_tabuladas.csv`.
* **`index.html`**, **`index.css`**, **`dashboard.js`**: Los archivos frontend del dashboard interactivo.
* **`server.py`**: Servidor local en Python para servir el dashboard en `http://localhost:8000`.
* **`cuestionario.xml`** / **`cuestionario.json`**: El diseño del cuestionario necesario para mapear códigos a textos legibles.
* **`extract_text.py`**: Script auxiliar para extracción de texto del XML del cuestionario.

---

## 🛠️ Instalación y Configuración

### 1. Requisitos Previos
Asegúrate de tener instalado Python 3.8 o superior.

### 2. Instalar Dependencias
Instala los paquetes necesarios de Python utilizando `pip`:
```bash
pip install pandas openpyxl python-dotenv requests
```

### 3. Configurar Variables de Entorno
Crea un archivo llamado `.env` en la raíz del proyecto (este archivo está excluido en `.gitignore` para proteger tus claves) y añade tus credenciales de SurveyToGo:
```env
S2T_API_KEY=tu_api_key_aqui
S2T_USERNAME=tu_nombre_de_usuario
S2T_PASSWORD=tu_contraseña_s2t
```
*Nota: El formato de autenticación requiere el formato `API_KEY/Usuario` en Dooblo, el cual se genera automáticamente a partir de estas variables.*

---

## 💻 Uso

### Paso 1: Descargar y Tabular Datos
Para descargar las últimas entrevistas desde la API de SurveyToGo y generar los archivos de Excel/CSV tabulados, ejecuta:
```bash
python descargar_y_tabular.py
```
Este script leerá el archivo `cuestionario.json` para decodificar las respuestas de cada entrevista y creará o actualizará:
* `encuestas_tabuladas.xlsx`
* `encuestas_tabuladas.csv`

### Paso 2: Iniciar el Dashboard
Para levantar el servidor web local y explorar la visualización interactiva de las encuestas:
```bash
python server.py
```
Abre tu navegador web e ingresa a: **[http://localhost:8000](http://localhost:8000)**.

---

## 🔒 Seguridad
Las credenciales de acceso a la API y cuentas se administran mediante variables de entorno en un archivo `.env`. **Nunca confirmes ni subas el archivo `.env` al repositorio remoto.**
El archivo `.gitignore` ya está preconfigurado para evitar subir credenciales accidentales o archivos de caché temporales.
