# Configuración de la aplicación ETL
import os

# Configuración de base de datos
DATABASE_NAME = "data_normalizer.db"
DATABASE_PATH = os.path.join(os.getcwd(), DATABASE_NAME)

# Configuración de archivos
UPLOAD_FOLDER = "uploads"
EXPORT_FOLDER = "exports"

# Crear carpetas si no existen
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)
if not os.path.exists(EXPORT_FOLDER):
    os.makedirs(EXPORT_FOLDER)

# Configuración de normalización
NORMALIZATION_RULES = {
    "remove_duplicates": True,
    "remove_empty_rows": True,
    "trim_whitespace": True,
    "standardize_dates": True,
    "remove_special_chars": False,
}

# Columnas permitidas para carga
ALLOWED_EXTENSIONS = {'csv', 'xlsx', 'xls'}