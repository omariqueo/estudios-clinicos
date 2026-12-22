from pathlib import Path

import pandas as pd

from data_loader import load_notes
from anonymizer import anonymize_notes, PATTERNS

from extractor import (
    extract_age,
    extract_hba1c,
    extract_vfg,
    extract_diagnosis,
    extract_insulin,
    extract_pregnancy,
    extract_other_study,
)

from eligibility import (
    evaluate_age,
    evaluate_hba1c,
    evaluate_diagnosis,
    evaluate_renal,
    evaluate_insulin,
    evaluate_pregnancy,
    evaluate_other_study,
    classify_eligibility,
)

from alerts import generate_patient_codes, generate_alert


PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_DIR = PROJECT_ROOT / "outputs"


def main():
    # 1. Cargar y anonimizar las notas.
    notes = load_notes()
    anonymized_notes = anonymize_notes(notes)

    # 2. Asignar códigos internos a los pacientes.
    patient_codes = generate_patient_codes(anonymized_notes)

    alerts = []

    # 3. Procesar cada nota.
    for _, row in anonymized_notes.iterrows():
        text = row["texto"]

        # Extraer información clínica.
        age = extract_age(text)
        hba1c = extract_hba1c(text)
        vfg = extract_vfg(text)
        diagnosis = extract_diagnosis(text)
        insulin = extract_insulin(text)
        pregnancy = extract_pregnancy(text)
        other_study = extract_other_study(text)

        # Evaluar criterios de inclusión.
        inclusion_results = {
            "edad": evaluate_age(age),
            "diagnostico": evaluate_diagnosis(diagnosis),
            "hba1c": evaluate_hba1c(hba1c),
        }

        # Recuperar sexo biológico.
        sex_code = row["sexo_biologico_codigo"]

        if pd.isna(sex_code):
            sex_code = None
        else:
            sex_code = int(sex_code)

        # Evaluar criterios de exclusión.
        exclusion_results = {
            "renal": evaluate_renal(vfg),
            "insulina": evaluate_insulin(insulin),
            "embarazo": evaluate_pregnancy(
                pregnancy,
                age,
                sex_code
            ),
            "otro_estudio": evaluate_other_study(other_study),
        }

        # Clasificar elegibilidad.
        eligibility = classify_eligibility(
            inclusion_results,
            exclusion_results
        )

        # Generar aviso médico.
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

    # 4. Comprobar privacidad y límite de palabras.
    print("=== AUDITORÍA DE AVISOS MÉDICOS ===")

    privacy_errors = 0
    length_errors = 0
    maximum_words = 0

    for alert in alerts:
        message = alert["aviso"]
        word_count = len(message.split())

        maximum_words = max(maximum_words, word_count)

        if any(pattern.search(message) for pattern in PATTERNS.values()):
            privacy_errors += 1

        if word_count > 60:
            length_errors += 1

    print(f"Avisos generados: {len(alerts)}")
    print(f"Máximo de palabras en un aviso: {maximum_words}")
    print(f"Avisos con más de 60 palabras: {length_errors}")
    print(f"Avisos con PII detectable: {privacy_errors}")

    # 5. Guardar los avisos sin identificadores originales.
    OUTPUT_DIR.mkdir(exist_ok=True)

    output_file = OUTPUT_DIR / "avisos_medicos.csv"

    pd.DataFrame(alerts).to_csv(
        output_file,
        index=False,
        encoding="utf-8-sig"
    )

    print(f"\nAvisos guardados en: {output_file}")

    print("\n=== RESUMEN DE RESULTADOS ===")

    results = pd.Series(
        [alert["resultado"] for alert in alerts]
    ).value_counts()

    for result, count in results.items():
        print(f"{result}: {count}")

    print("\n=== EJEMPLOS DE AVISOS ===")

    for alert in alerts[:5]:
        print(f"\n{alert['aviso']}")
        print(f"Estado médico: {alert['estado_medico']}")


if __name__ == "__main__":
    main()
