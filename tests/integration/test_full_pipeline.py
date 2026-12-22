import re

import pandas as pd

from src.data_loader import load_notes
from src.anonymizer import anonymize_notes, PATTERNS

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
    evaluate_diagnosis,
    evaluate_renal,
    evaluate_insulin,
    evaluate_pregnancy,
    evaluate_other_study,
    classify_eligibility,
)

from src.alerts import generate_patient_codes, generate_alert


def test_full_pipeline():
    # 1. Cargar las notas
    notes = load_notes()

    assert len(notes) == 60

    original_notes = notes.copy()

    # 2. Anonimizar las notas
    anonymized_notes = anonymize_notes(notes)

    # Comprobar que no se modificó el DataFrame original
    pd.testing.assert_frame_equal(notes, original_notes)

    # Comprobar que se eliminaron las columnas innecesarias
    assert "medico_id" not in anonymized_notes.columns
    assert "tipo_identificador" not in anonymized_notes.columns

    # 3. Asignar códigos internos
    patient_codes = generate_patient_codes(anonymized_notes)

    assert len(patient_codes) == anonymized_notes["paciente_id"].nunique()

    alerts = []

    # 4. Procesar cada nota
    for _, row in anonymized_notes.iterrows():
        text = row["texto"]

        # Extracción
        age = extract_age(text)
        hba1c = extract_hba1c(text)
        vfg = extract_vfg(text)
        diagnosis = extract_diagnosis(text)
        insulin = extract_insulin(text)
        pregnancy = extract_pregnancy(text)
        other_study = extract_other_study(text)

        # Criterios de inclusión
        inclusion_results = {
            "edad": evaluate_age(age),
            "diagnostico": evaluate_diagnosis(diagnosis),
            "hba1c": evaluate_hba1c(hba1c),
        }

        # Recuperar sexo biológico
        sex_code = row["sexo_biologico_codigo"]

        if pd.isna(sex_code):
            sex_code = None
        else:
            sex_code = int(sex_code)

        # Criterios de exclusión
        exclusion_results = {
            "renal": evaluate_renal(vfg),
            "insulina": evaluate_insulin(insulin),
            "embarazo": evaluate_pregnancy(
                pregnancy, age, sex_code
            ),
            "otro_estudio": evaluate_other_study(other_study),
        }

        # Clasificación
        eligibility = classify_eligibility(
            inclusion_results,
            exclusion_results
        )

        assert eligibility in {
            "posible_candidato",
            "no_candidato",
            "revisar",
        }

        # Generación de aviso
        patient_code = patient_codes[row["paciente_id"]]

        alert_message = generate_alert(
            patient_code,
            eligibility,
            inclusion_results,
            exclusion_results
        )

        alerts.append({
            "codigo_paciente": patient_code,
            "resultado": eligibility,
            "aviso": alert_message,
            "estado_medico": "pendiente",
        })

    # 5. Comprobar resultados
    assert len(alerts) == 60

    valid_results = {
        "posible_candidato",
        "no_candidato",
        "revisar",
    }

    for alert in alerts:
        assert alert["resultado"] in valid_results
        assert re.fullmatch(
            r"PAC-\d{3}",
            alert["codigo_paciente"]
        )

        # Máximo de 60 palabras
        assert len(alert["aviso"].split()) <= 60

        # Sin información personal detectable
        for pattern in PATTERNS.values():
            assert not pattern.search(alert["aviso"])

        # El aviso no debe incluir el identificador original
        assert alert["codigo_paciente"] in alert["aviso"]

        assert alert["estado_medico"] == "pendiente"

    # 6. Comprobar que se generó un aviso por nota
    assert len(alerts) == len(anonymized_notes)
