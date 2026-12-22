from datetime import date


REFERENCE_DATE = date(2026, 12, 16)


def make_criterion_result(status, evidence=None):
    return {
        "estado": status,
        "evidencia": evidence
    }


# --------------------------------------------------
# CRITERIOS DE INCLUSIÓN
# --------------------------------------------------

def evaluate_age(age_result):
    if age_result["estado"] == "sin_info":
        return make_criterion_result("sin_info")

    age = age_result["valor"]

    if 40 <= age <= 75:
        return make_criterion_result(
            "cumple",
            age_result["evidencia"]
        )

    return make_criterion_result(
        "no_cumple",
        age_result["evidencia"]
    )


def evaluate_diagnosis(diagnosis_result):
    if diagnosis_result["estado"] == "sin_info":
        return make_criterion_result("sin_info")

    diagnosis = diagnosis_result["valor"]

    # Debe ser diabetes mellitus tipo 2.
    if diagnosis["tipo"] != 2:
        return make_criterion_result(
            "no_cumple",
            diagnosis_result["evidencia"]
        )

    diagnosis_date = diagnosis["fecha"]

    if diagnosis_date is None:
        return make_criterion_result("sin_info")

    year = diagnosis_date["año"]
    month = diagnosis_date["mes"]

    # Si solo conocemos el año, no podemos determinar
    # con precisión el cumplimiento en el año límite.
    if month is None:
        if year < REFERENCE_DATE.year - 1:
            return make_criterion_result(
                "cumple",
                diagnosis_result["evidencia"]
            )

        if year > REFERENCE_DATE.year - 1:
            return make_criterion_result(
                "no_cumple",
                diagnosis_result["evidencia"]
            )

        return make_criterion_result("sin_info")

    # Fecha límite: 16 de diciembre de 2025.
    cutoff = date(
        REFERENCE_DATE.year - 1,
        REFERENCE_DATE.month,
        REFERENCE_DATE.day
    )

    # Como la extracción solo tiene mes y año,
    # usamos el primer día del mes para identificar
    # si la fecha está antes, después o en el mes límite.
    extracted_month = date(year, month, 1)

    if extracted_month < date(cutoff.year, cutoff.month, 1):
        return make_criterion_result(
            "cumple",
            diagnosis_result["evidencia"]
        )

    if extracted_month > date(cutoff.year, cutoff.month, 1):
        return make_criterion_result(
            "no_cumple",
            diagnosis_result["evidencia"]
        )

    # Diciembre de 2025: falta el día exacto.
    return make_criterion_result("sin_info")


def evaluate_hba1c(hba1c_result):
    if hba1c_result["estado"] == "sin_info":
        return make_criterion_result("sin_info")

    value = hba1c_result["valor"]

    if 7.5 <= value <= 10.0:
        return make_criterion_result(
            "cumple",
            hba1c_result["evidencia"]
        )

    return make_criterion_result(
        "no_cumple",
        hba1c_result["evidencia"]
    )


# --------------------------------------------------
# CRITERIOS DE EXCLUSIÓN
# --------------------------------------------------

def evaluate_renal(vfg_result):
    if vfg_result["estado"] == "sin_info":
        return make_criterion_result("sin_info")

    vfg = vfg_result["valor"]

    # La exclusión se activa si VFG < 30.
    if vfg < 30:
        return make_criterion_result(
            "cumple",
            vfg_result["evidencia"]
        )

    return make_criterion_result(
        "no_cumple",
        vfg_result["evidencia"]
    )


def evaluate_insulin(insulin_result):
    if insulin_result["estado"] == "sin_info":
        return make_criterion_result("sin_info")

    if insulin_result["valor"] is True:
        return make_criterion_result(
            "cumple",
            insulin_result["evidencia"]
        )

    return make_criterion_result(
        "no_cumple",
        insulin_result["evidencia"]
    )


def evaluate_pregnancy(pregnancy_result, age_result, sex_code):
    # Código 1: hombre. El criterio no aplica.
    if sex_code == 1:
        return make_criterion_result("no_aplica")

    # Código 2: mujer.
    if sex_code != 2:
        return make_criterion_result("sin_info")

    # Si conocemos que tiene más de 50 años, no aplica.
    if age_result["estado"] == "encontrado":
        if age_result["valor"] > 50:
            return make_criterion_result("no_aplica")

    # Si no conocemos la edad y existe evidencia de embarazo,
    # no podemos determinar si el criterio aplica.
    elif pregnancy_result["estado"] == "encontrado":
        if pregnancy_result["valor"] is True:
            return make_criterion_result("sin_info")

    # No hay información sobre embarazo.
    if pregnancy_result["estado"] == "sin_info":
        return make_criterion_result("sin_info")

    # Mujer de 50 años o menos: evaluamos el embarazo.
    if pregnancy_result["valor"] is True:
        return make_criterion_result(
            "cumple", pregnancy_result["evidencia"]
        )

    return make_criterion_result(
        "no_cumple", pregnancy_result["evidencia"]
    )


def evaluate_other_study(study_result):
    if study_result["estado"] == "sin_info":
        return make_criterion_result("sin_info")

    study = study_result["valor"]
    study_status = study["estado"]

    # Participación actual: activa la exclusión.
    if study_status == "actual":
        return make_criterion_result(
            "cumple",
            study_result["evidencia"]
        )

    # No participa: no activa la exclusión.
    if study_status == "no_participa":
        return make_criterion_result(
            "no_cumple",
            study_result["evidencia"]
        )

    # Estudio finalizado: comprobar los últimos 6 meses.
    if study_status == "finalizado":
        termination = study["fecha_termino"]
        year = termination["año"]
        month = termination["mes"]

        # Fecha límite: 16 de junio de 2026.
        cutoff = date(
            REFERENCE_DATE.year,
            REFERENCE_DATE.month - 6,
            REFERENCE_DATE.day
        )

        extracted_month = date(year, month, 1)

        if extracted_month > date(cutoff.year, cutoff.month, 1):
            return make_criterion_result(
                "cumple",
                study_result["evidencia"]
            )

        if extracted_month < date(cutoff.year, cutoff.month, 1):
            return make_criterion_result(
                "no_cumple",
                study_result["evidencia"]
            )

        # Junio de 2026: falta el día exacto.
        return make_criterion_result("sin_info")

    return make_criterion_result("sin_info")



def classify_eligibility(inclusion_results, exclusion_results):
    """
    Clasifica la elegibilidad usando los resultados de los criterios.

    inclusion_results: diccionario con los criterios de inclusión.
    exclusion_results: diccionario con los criterios de exclusión.
    """

    # 1. Incumplir una inclusión descarta al paciente.
    if any(
        result["estado"] == "no_cumple"
        for result in inclusion_results.values()
    ):
        return "no_candidato"

    # 2. Cumplir una exclusión descarta al paciente.
    if any(
        result["estado"] == "cumple"
        for result in exclusion_results.values()
    ):
        return "no_candidato"

    # 3. Revisar si falta información.
    if any(
        result["estado"] != "cumple"
        for result in inclusion_results.values()
    ):
        return "revisar"

    if any(
        result["estado"] == "sin_info"
        for result in exclusion_results.values()
    ):
        return "revisar"

    # 4. Todas las inclusiones cumplen y no hay exclusiones activas.
    return "posible_candidato"
