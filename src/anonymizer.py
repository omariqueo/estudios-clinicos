import re

import pandas as pd


# Patrones de datos personales
PATTERNS = {
    "email": re.compile(
        r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
    ),

    "rut": re.compile(
        r"(?<!\d)(?:\d{1,2}\.?\d{3}\.?\d{3}|\d{7,8})-[\dkK](?!\w)"
    ),

    "telefono": re.compile(
        r"(?<!\d)(?:\+?56\s?)?9\s?\d{4}\s?\d{4}(?!\d)"
    ),


    "nombre": re.compile(
        r"(?i)(datos de contacto:\s*)"
        r"[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+"
        r"(?:\s+[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+){1,2}"
    ),
}


def anonymize_text(text: str) -> str:
    """
    Reemplaza datos personales identificables por etiquetas.
    """
    if pd.isna(text):
        return ""

    anonymized = str(text)

    for category, pattern in PATTERNS.items():
        if category == "nombre":
            anonymized = pattern.sub(
                r"\1[NOMBRE_ANONIMIZADO]",
                anonymized
            )
        else:
            anonymized = pattern.sub(
                f"[{category.upper()}_ANONIMIZADO]",
                anonymized
            )

    return anonymized


def anonymize_notes(notes: pd.DataFrame) -> pd.DataFrame:
    """
    Genera una copia anonimizada de las notas.

    No modifica el DataFrame original.
    """
    anonymized_notes = notes.copy()

    anonymized_notes["texto"] = (
        anonymized_notes["texto"].apply(anonymize_text)
    )

    # El identificador del médico y el tipo de identificador
    # no son necesarios para evaluar los criterios.
    anonymized_notes = anonymized_notes.drop(
        columns=["medico_id", "tipo_identificador"],
        errors="ignore"
    )

    return anonymized_notes
