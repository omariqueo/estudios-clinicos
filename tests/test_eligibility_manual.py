import pandas as pd

from src.data_loader import load_notes
from src.anonymizer import anonymize_notes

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
    evaluate_diagnosis,
    evaluate_hba1c,
    evaluate_renal,
    evaluate_insulin,
    evaluate_pregnancy,
    evaluate_other_study,
)


def main():
    notes = anonymize_notes(load_notes())
    results = []

    for _, row in notes.iterrows():
        text = row["texto"]

        # 1. Extraer información
        age = extract_age(text)
        diagnosis = extract_diagnosis(text)
        hba1c = extract_hba1c(text)
        vfg = extract_vfg(text)
        insulin = extract_insulin(text)
        pregnancy = extract_pregnancy(text)
        other_study = extract_other_study(text)

        # 2. Evaluar cada criterio individualmente
        evaluations = {
            "edad": evaluate_age(age),
            "diagnostico": evaluate_diagnosis(diagnosis),
            "hba1c": evaluate_hba1c(hba1c),
            "renal": evaluate_renal(vfg),
            "insulina": evaluate_insulin(insulin),
            "embarazo": evaluate_pregnancy(
                pregnancy,
                age,
                row["sexo_biologico_codigo"]
            ),
            "otro_estudio": evaluate_other_study(other_study),
        }

        result = {
            "nota_id": row["nota_id"],
            "sexo_codigo": row["sexo_biologico_codigo"],
        }

        for criterion, evaluation in evaluations.items():
            result[criterion] = evaluation["estado"]

        results.append(result)

    df = pd.DataFrame(results)

    # 3. Mostrar distribución de estados por criterio
    criteria = [
        "edad",
        "diagnostico",
        "hba1c",
        "renal",
        "insulina",
        "embarazo",
        "otro_estudio",
    ]

    print("\n=== DISTRIBUCIÓN DE ESTADOS POR CRITERIO ===")

    for criterion in criteria:
        print(f"\n{criterion.upper()}")
        print(df[criterion].value_counts(dropna=False).to_string())

    # 4. Mostrar criterios que requieren revisión
    print("\n=== NOTAS CON INFORMACIÓN INSUFICIENTE ===")

    for criterion in criteria:
        missing = df[df[criterion] == "sin_info"]

        if not missing.empty:
            print(f"\n{criterion.upper()}:")
            print(missing["nota_id"].tolist())

    # 5. Mostrar evaluación del embarazo
    print("\n=== EVALUACIÓN DE EMBARAZO ===")
    print(
        df.groupby(
            ["sexo_codigo", "embarazo"],
            dropna=False
        ).size().to_string()
    )


if __name__ == "__main__":
    main()
