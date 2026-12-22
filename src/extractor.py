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


# Meses en español para normalizar las fechas
MONTHS = {
    "enero": 1,
    "febrero": 2,
    "marzo": 3,
    "abril": 4,
    "mayo": 5,
    "junio": 6,
    "julio": 7,
    "agosto": 8,
    "septiembre": 9,
    "octubre": 10,
    "noviembre": 11,
    "diciembre": 12
}


def extract_diagnosis(text):
    # Buscar el tipo de diabetes
    diagnosis_pattern = re.compile(
        r"\bdiabetes\s+mellitus\s+tipo\s*(1|2)\b",
        re.IGNORECASE
    )

    diagnosis_match = diagnosis_pattern.search(text)

    if not diagnosis_match:
        return make_result()

    diabetes_type = int(diagnosis_match.group(1))

    # Asignar código CIE-10 según el tipo de diabetes
    cie10_codes = {
        1: "E10",
        2: "E11"
    }

    cie10_code = cie10_codes[diabetes_type]

    # Buscar una fecha asociada al diagnóstico
    date_pattern = re.compile(
        r"\b(?:diagnosticad[ao]?\s+en|desde)\s+"
        r"(?:(enero|febrero|marzo|abril|mayo|junio|julio|"
        r"agosto|septiembre|octubre|noviembre|diciembre)"
        r"\s+de\s+)?(\d{4})\b",
        re.IGNORECASE
    )

    # Buscar la fecha después de la mención del diagnóstico
    remaining_text = text[diagnosis_match.end():]
    date_match = date_pattern.search(remaining_text)

    diagnosis_date = None

    if date_match:
        year = int(date_match.group(2))
        month_name = date_match.group(1)

        diagnosis_date = {
            "mes": MONTHS[month_name.lower()] if month_name else None,
            "año": year
        }

        evidence = text[
            diagnosis_match.start():
            diagnosis_match.end() + date_match.end()
        ].strip()

    else:
        evidence = diagnosis_match.group(0)

    return make_result(
        value={
            "tipo": diabetes_type,
            "codigo_cie10": cie10_code,
            "fecha": diagnosis_date
        },
        evidence=evidence
    )


def extract_insulin(text):
    # Buscar menciones de uso o no uso de insulina
    pattern = re.compile(
        r"\b(?:sin\s+insulina|no\s+(?:usa|utiliza|recibe)\s+insulina)\b"
        r"|\binsulina\b",
        re.IGNORECASE
    )

    match = pattern.search(text)

    if not match:
        return make_result()

    evidence = match.group(0)

    # Identificar negación explícita
    if re.fullmatch(
        r"(?:sin\s+insulina|no\s+(?:usa|utiliza|recibe)\s+insulina)",
        evidence,
        re.IGNORECASE
    ):
        return make_result(
            value=False,
            evidence=evidence
        )

    return make_result(
        value=True,
        evidence=evidence
    )


def extract_pregnancy(text):
    positive_pattern = re.compile(
        r"\bcursa\s+embarazo(?:\s+de\s+\d+\s+semanas?)?",
        re.IGNORECASE
    )

    negative_pattern = re.compile(
        r"\btest\s+de\s+embarazo\s+negativo\b",
        re.IGNORECASE
    )

    positive_match = positive_pattern.search(text)
    negative_match = negative_pattern.search(text)

    # Si hay evidencia contradictoria, no asumir un resultado.
    if positive_match and negative_match:
        return make_result()

    if positive_match:
        return make_result(
            value=True,
            evidence=positive_match.group(0)
        )

    if negative_match:
        return make_result(
            value=False,
            evidence=negative_match.group(0)
        )

    return make_result()


def extract_other_study(text):
    # Participación actual
    current_pattern = re.compile(
        r"\bparticipa actualmente en el estudio\b"
        r"(?:\s+[A-Z]{2,}-\d+)?",
        re.IGNORECASE
    )

    # Negación explícita de participación
    negative_pattern = re.compile(
        r"\bno participa en otros estudios clínicos\b",
        re.IGNORECASE
    )

    # Estudio anterior con fecha de término
    finished_pattern = re.compile(
        r"\bparticipó en un estudio que terminó en "
        r"(enero|febrero|marzo|abril|mayo|junio|"
        r"julio|agosto|septiembre|octubre|noviembre|diciembre)"
        r"\s+de\s+(\d{4})",
        re.IGNORECASE
    )

    current_match = current_pattern.search(text)
    negative_match = negative_pattern.search(text)
    finished_match = finished_pattern.search(text)

    # Si hay evidencia contradictoria, no asumir un resultado.
    matches = [
        match for match in
        [current_match, negative_match, finished_match]
        if match
    ]

    if len(matches) > 1:
        return make_result()

    if current_match:
        return make_result(
            value={"estado": "actual"},
            evidence=current_match.group(0)
        )

    if negative_match:
        return make_result(
            value={"estado": "no_participa"},
            evidence=negative_match.group(0)
        )

    if finished_match:
        month_name = finished_match.group(1).lower()
        year = int(finished_match.group(2))

        return make_result(
            value={
                "estado": "finalizado",
                "fecha_termino": {
                    "mes": MONTHS[month_name],
                    "año": year
                }
            },
            evidence=finished_match.group(0)
        )

    return make_result()
