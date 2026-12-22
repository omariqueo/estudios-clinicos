import re


def generate_patient_codes(notes):
    """
    Asigna un código PAC-### a cada paciente.
    El identificador original se utiliza internamente,
    pero nunca se incluye en el aviso.
    """
    patient_ids = notes["paciente_id"].drop_duplicates().tolist()

    return {
        patient_id: f"PAC-{index:03d}"
        for index, patient_id in enumerate(patient_ids, start=1)
    }


def generate_alert(patient_code, eligibility, inclusion_results,
                   exclusion_results):
    """
    Genera un aviso médico de máximo 60 palabras.
    No incorpora evidencias ni identificadores originales.
    """

    if not re.fullmatch(r"PAC-\d{3}", str(patient_code)):
        raise ValueError("El código de paciente no tiene formato válido.")

    reasons = []

    for criterion, result in inclusion_results.items():
        if result["estado"] == "no_cumple":
            reasons.append(f"no cumple {criterion}")
        elif result["estado"] == "sin_info":
            reasons.append(f"falta información sobre {criterion}")

    for criterion, result in exclusion_results.items():
        if result["estado"] == "cumple":
            reasons.append(f"presenta exclusión por {criterion}")
        elif result["estado"] == "sin_info":
            reasons.append(f"falta información sobre {criterion}")

    if eligibility == "posible_candidato":
        message = (
            f"{patient_code}: posible candidato al estudio EST-01. "
            "Cumple los criterios evaluados. "
            "Se solicita revisión médica."
        )

    elif eligibility == "no_candidato":
        reason_text = "; ".join(reasons) if reasons else (
            "No cumple los criterios de elegibilidad."
        )
        message = (
            f"{patient_code}: no candidato al estudio EST-01. "
            f"Motivo: {reason_text}."
        )

    elif eligibility == "revisar":
        reason_text = "; ".join(reasons) if reasons else (
            "Se requiere información adicional."
        )
        message = (
            f"{patient_code}: requiere revisión para EST-01. "
            f"Motivo: {reason_text}."
        )

    else:
        raise ValueError(f"Resultado de elegibilidad desconocido: {eligibility}")

    word_count = len(message.split())

    if word_count > 60:
        raise ValueError(
            f"El aviso supera el límite de 60 palabras: {word_count}"
        )

    return message
