import re


def make_result(value=None, evidence=None):
    """
    Construye una respuesta estandarizada de extracción.
    """
    if value is None:
        return {
            "valor": None,
            "estado": "sin_info",
            "evidencia": None
        }

    return {
        "valor": value,
        "estado": "encontrado",
        "evidencia": evidence
    }


def extract_age(text):
    """
    Extrae la edad expresada en años.
    Ejemplo: 'Paciente hombre de 50 años.'
    """
    pattern = re.compile(
        r"\b(?:de\s+)?(\d{1,3})\s+años\b",
        re.IGNORECASE
    )

    match = pattern.search(text)

    if not match:
        return make_result()

    age = int(match.group(1))

    return make_result(
        value=age,
        evidence=match.group(0)
    )


def extract_hba1c(text):
    """
    Extrae el valor de HbA1c.
    Acepta coma o punto decimal.
    Ejemplos: 'HbA1c 9,1 %' o 'HbA1c: 8.5%'.
    """
    pattern = re.compile(
        r"\bHbA1c\b\s*[:=]?\s*(\d{1,2}(?:[,.]\d+)?)\s*%",
        re.IGNORECASE
    )

    match = pattern.search(text)

    if not match:
        return make_result()

    value = float(match.group(1).replace(",", "."))

    return make_result(
        value=value,
        evidence=match.group(0)
    )


def extract_vfg(text):
    """
    Extrae la tasa de filtración glomerular (VFG).
    Ejemplo: 'VFG estimada 91 mL/min'.
    """
    pattern = re.compile(
        r"\bVFG\b"
        r"(?:\s+estimada)?"
        r"\s*[:=]?\s*"
        r"(\d+(?:[,.]\d+)?)"
        r"\s*(?:mL\s*/\s*min)?",
        re.IGNORECASE
    )

    match = pattern.search(text)

    if not match:
        return make_result()

    value = float(match.group(1).replace(",", "."))

    return make_result(
        value=value,
        evidence=match.group(0)
    )
