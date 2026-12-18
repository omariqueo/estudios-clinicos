from pathlib import Path

import pandas as pd


# Directorios del proyecto
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"

# Archivos de entrada
NOTES_FILE = DATA_DIR / "notas_clinicas.csv"
LABELS_FILE = DATA_DIR / "etiquetas.csv"


def load_notes() -> pd.DataFrame:
    """
    Carga las notas clínicas desde el archivo CSV.
    """
    if not NOTES_FILE.exists():
        raise FileNotFoundError(f"No se encontró el archivo: {NOTES_FILE}")

    notes = pd.read_csv(NOTES_FILE)

    required_columns = {
        "nota_id",
        "paciente_id",
        "tipo_identificador",
        "sexo_biologico_codigo",
        "medico_id",
        "texto",
    }

    missing_columns = required_columns - set(notes.columns)

    if missing_columns:
        raise ValueError(
            f"Faltan columnas en notas_clinicas.csv: {sorted(missing_columns)}"
        )

    if notes["nota_id"].duplicated().any():
        raise ValueError("Existen identificadores de nota duplicados.")

    if notes["texto"].isna().any():
        raise ValueError("Existen notas sin contenido.")

    return notes


def load_labels() -> pd.DataFrame:
    """
    Carga las etiquetas de referencia desde el archivo CSV.
    """
    if not LABELS_FILE.exists():
        raise FileNotFoundError(f"No se encontró el archivo: {LABELS_FILE}")

    labels = pd.read_csv(LABELS_FILE)

    required_columns = {
        "nota_id",
        "resultado",
        "edad",
        "diagnostico",
        "hba1c",
        "embarazo",
        "renal",
        "insulina",
        "otro_estudio",
    }

    missing_columns = required_columns - set(labels.columns)

    if missing_columns:
        raise ValueError(
            f"Faltan columnas en etiquetas.csv: {sorted(missing_columns)}"
        )

    if labels["nota_id"].duplicated().any():
        raise ValueError("Existen identificadores duplicados en las etiquetas.")

    return labels
