import pandas as pd

from src.data_loader import load_notes
from src.anonymizer import anonymize_notes

from src.extractor import (
    extract_age,
    extract_hba1c,
    extract_vfg,
    extract_diagnosis
)


def main():
    # 1. Cargar y anonimizar las notas
    notes = load_notes()
    anonymized_notes = anonymize_notes(notes)

    results = []

    # 2. Ejecutar las funciones de extracción
    for _, row in anonymized_notes.iterrows():
        text = row["texto"]

        age = extract_age(text)
        hba1c = extract_hba1c(text)
        vfg = extract_vfg(text)
        diagnosis = extract_diagnosis(text)

        results.append({
            "nota_id": row["nota_id"],
            "edad": age["valor"],
            "hba1c": hba1c["valor"],
            "vfg": vfg["valor"],
            "diagnostico": diagnosis["valor"],
            "evidencia_edad": age["evidencia"],
            "evidencia_hba1c": hba1c["evidencia"],
            "evidencia_vfg": vfg["evidencia"],
            "evidencia_diagnostico": diagnosis["evidencia"]
        })

    results_df = pd.DataFrame(results)

    # 3. Resumen general de extracción
    print("=== RESUMEN DE EXTRACCIÓN ===")
    print(f"Notas procesadas: {len(results_df)}")

    for criterion in ["edad", "hba1c", "vfg", "diagnostico"]:
        found = results_df[criterion].notna().sum()
        missing = results_df[criterion].isna().sum()

        print(f"\n{criterion.upper()}")
        print(f"Valores extraídos: {found}")
        print(f"Información no encontrada: {missing}")

    # 4. Mostrar valores numéricos extraídos
    print("\n=== VALORES EXTRAÍDOS ===")
    print(
        results_df[
            ["nota_id", "edad", "hba1c", "vfg"]
        ].to_string(index=False)
    )

    # 5. Mostrar resultados de extracción del diagnóstico
    print("\n=== RESULTADOS DE EXTRACCIÓN DE DIAGNÓSTICO ===")

    for _, row in results_df.iterrows():
        print(f"\n{row['nota_id']}")

        diagnosis = row["diagnostico"]

        if diagnosis is None:
            print("Diagnóstico: No identificado")
        else:
            print(f"Tipo de diabetes: {diagnosis['tipo']}")
            print(f"Fecha: {diagnosis['fecha']}")

        print(f"Evidencia: {row['evidencia_diagnostico']}")

    # 6. Mostrar notas con información faltante
    print("\n=== INFORMACIÓN NO ENCONTRADA ===")

    missing = results_df[
        results_df[
            ["edad", "hba1c", "vfg", "diagnostico"]
        ].isna().any(axis=1)
    ]

    if missing.empty:
        print("No se encontraron datos faltantes.")
    else:
        print(
            missing[
                ["nota_id", "edad", "hba1c", "vfg", "diagnostico"]
            ].to_string(index=False)
        )

    # 7. Validar que las evidencias existan literalmente
    # en las notas anonimizadas.
    print("\n=== VALIDACIÓN DE EVIDENCIAS ===")

    evidence_columns = [
        "evidencia_edad",
        "evidencia_hba1c",
        "evidencia_vfg",
        "evidencia_diagnostico"
    ]

    notes_by_id = anonymized_notes.set_index("nota_id")["texto"]

    total_evidences = 0
    valid_evidences = 0

    for column in evidence_columns:
        criterion = column.replace("evidencia_", "")
        invalid_ids = []
        valid_count = 0

        for _, row in results_df.iterrows():
            evidence = row[column]

            if evidence is None or pd.isna(evidence):
                continue

            total_evidences += 1
            original_text = notes_by_id.loc[row["nota_id"]]

            if evidence in original_text:
                valid_evidences += 1
                valid_count += 1
            else:
                invalid_ids.append(row["nota_id"])

        print(f"\n{criterion.upper()}")
        print(f"Evidencias válidas: {valid_count}")
        print(f"Evidencias inválidas: {len(invalid_ids)}")

        if invalid_ids:
            print(f"Notas con evidencia inválida: {invalid_ids}")

    print("\n=== RESULTADO GENERAL DE EVIDENCIAS ===")
    print(f"Evidencias verificadas: {total_evidences}")
    print(f"Evidencias literales: {valid_evidences}")
    print(f"Evidencias no verificadas: {total_evidences - valid_evidences}")

    if total_evidences == valid_evidences:
        print("Todas las evidencias corresponden literalmente a las notas.")
    else:
        print("Se encontraron evidencias que requieren revisión.")


if __name__ == "__main__":
    main()
    