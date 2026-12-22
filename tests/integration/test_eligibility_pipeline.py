from src.extractor import (
    extract_age,
    extract_hba1c,
    extract_vfg,
    extract_diagnosis,
    extract_insulin,
    extract_pregnancy,
    extract_other_study,
)

from src.eligibility import (
    evaluate_age,
    evaluate_hba1c,
    evaluate_renal,
    evaluate_diagnosis,
    evaluate_insulin,
    evaluate_pregnancy,
    evaluate_other_study,
    classify_eligibility,
)


def evaluate_note(text, sex_code):
    # 1. Extraer información desde la nota
    age = extract_age(text)
    hba1c = extract_hba1c(text)
    vfg = extract_vfg(text)
    diagnosis = extract_diagnosis(text)
    insulin = extract_insulin(text)
    pregnancy = extract_pregnancy(text)
    other_study = extract_other_study(text)

    # 2. Evaluar criterios de inclusión
    inclusion = {
        "edad": evaluate_age(age),
        "diagnostico": evaluate_diagnosis(diagnosis),
        "hba1c": evaluate_hba1c(hba1c),
    }

    # 3. Evaluar criterios de exclusión
    exclusion = {
        "renal": evaluate_renal(vfg),
        "insulina": evaluate_insulin(insulin),
        "embarazo": evaluate_pregnancy(pregnancy, age, sex_code),
        "otro_estudio": evaluate_other_study(other_study),
    }

    # 4. Clasificar elegibilidad
    classification = classify_eligibility(inclusion, exclusion)

    return {
        "inclusion": inclusion,
        "exclusion": exclusion,
        "clasificacion": classification,
    }


def test_possible_candidate():
    text = (
        "Paciente hombre de 55 años. "
        "Diabetes mellitus tipo 2 diagnosticada en enero de 2020. "
        "HbA1c 8,2 %. "
        "VFG 90 mL/min. "
        "No usa insulina. "
        "No participa en otros estudios clínicos."
    )

    result = evaluate_note(text, sex_code=1)

    assert result["clasificacion"] == "posible_candidato"


def test_no_candidate_due_to_insulin():
    text = (
        "Paciente hombre de 55 años. "
        "Diabetes mellitus tipo 2 diagnosticada en enero de 2020. "
        "HbA1c 8,2 %. "
        "VFG 90 mL/min. "
        "Actualmente utiliza insulina. "
        "No participa en otros estudios clínicos."
    )

    result = evaluate_note(text, sex_code=1)

    assert result["clasificacion"] == "no_candidato"


def test_review_due_to_missing_information():
    text = (
        "Paciente hombre de 55 años. "
        "Diabetes mellitus tipo 2 diagnosticada en enero de 2020. "
        "VFG 90 mL/min. "
        "No usa insulina. "
        "No participa en otros estudios clínicos."
    )

    result = evaluate_note(text, sex_code=1)

    assert result["clasificacion"] == "revisar"
