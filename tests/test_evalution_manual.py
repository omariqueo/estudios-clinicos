import pandas as pd

from src.data_loader import load_notes, load_labels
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
    classify_eligibility,
)


def normalize_label(label):
    """Unifica la etiqueta de referencia con el nombre del sistema."""
    if label == "candidato":
        return "posible_candidato"
    return label


def calculate_metrics(df):
    classes = [
        "posible_candidato",
        "no_candidato",
        "revisar",
    ]

    print("\n=== MÉTRICAS POR CLASE ===")

    f1_scores = []

    for label in classes:
        true_positive = (
            (df["resultado_real"] == label)
            & (df["resultado_sistema"] == label)
        ).sum()

        false_positive = (
            (df["resultado_real"] != label)
            & (df["resultado_sistema"] == label)
        ).sum()

        false_negative = (
            (df["resultado_real"] == label)
            & (df["resultado_sistema"] != label)
        ).sum()

        precision = (
            true_positive / (true_positive + false_positive)
            if true_positive + false_positive > 0 else 0
        )

        recall = (
            true_positive / (true_positive + false_negative)
            if true_positive + false_negative > 0 else 0
        )

        f1 = (
            2 * precision * recall / (precision + recall)
            if precision + recall > 0 else 0
        )

        f1_scores.append(f1)

        print(f"\n{label.upper()}")
        print(f"Precisión: {precision:.3f}")
        print(f"Recall:    {recall:.3f}")
        print(f"F1:        {f1:.3f}")

    print(f"\nMacro-F1: {sum(f1_scores) / len(f1_scores):.3f}")


def main():
    # 1. Cargar y preparar datos
    notes = anonymize_notes(load_notes())
    labels = load_labels()

    results = []

    # 2. Evaluar cada nota
    for _, row in notes.iterrows():
        text = row["texto"]

        # Extracción
        age = extract_age(text)
        diagnosis = extract_diagnosis(text)
        hba1c = extract_hba1c(text)
        vfg = extract_vfg(text)
        insulin = extract_insulin(text)
        pregnancy = extract_pregnancy(text)
        other_study = extract_other_study(text)

        # Evaluación de criterios
        inclusion = {
            "edad": evaluate_age(age),
            "diagnostico": evaluate_diagnosis(diagnosis),
            "hba1c": evaluate_hba1c(hba1c),
        }

        exclusion = {
            "renal": evaluate_renal(vfg),
            "insulina": evaluate_insulin(insulin),
            "embarazo": evaluate_pregnancy(
                pregnancy,
                age,
                row["sexo_biologico_codigo"],
            ),
            "otro_estudio": evaluate_other_study(other_study),
        }

        # Clasificación final
        predicted = classify_eligibility(inclusion, exclusion)

        results.append({
            "nota_id": row["nota_id"],
            "resultado_sistema": predicted,
        })

    # 3. Comparar con las etiquetas de referencia
    predictions = pd.DataFrame(results)

    df = labels.merge(
        predictions,
        on="nota_id",
        how="left",
        validate="one_to_one",
    )

    df["resultado_real"] = df["resultado"].apply(normalize_label)

    if df["resultado_sistema"].isna().any():
        raise ValueError("Hay etiquetas sin una predicción correspondiente.")

    if len(df) != len(labels):
        raise ValueError("La cantidad de resultados evaluados no coincide con las etiquetas.")

    print(f"\nNotas procesadas: {len(notes)}")
    print(f"Notas etiquetadas: {len(labels)}")
    print(f"Notas utilizadas en la evaluación: {len(df)}")

    # 4. Distribución de resultados
    print("\n=== DISTRIBUCIÓN DE RESULTADOS ===")

    print("\nEtiquetas de referencia:")
    print(df["resultado_real"].value_counts().to_string())

    print("\nResultados del sistema:")
    print(df["resultado_sistema"].value_counts().to_string())

    # 5. Matriz de confusión
    print("\n=== MATRIZ DE CONFUSIÓN ===")

    matrix = pd.crosstab(
        df["resultado_real"],
        df["resultado_sistema"],
        rownames=["Real"],
        colnames=["Sistema"],
        dropna=False,
    )

    print(matrix)

    # 6. Exactitud y métricas
    accuracy = (
        df["resultado_real"] == df["resultado_sistema"]
    ).mean()

    print(f"\nExactitud: {accuracy:.3f}")

    calculate_metrics(df)

    # 7. Falsos descartes de candidatos
    false_dismissals = df[
        (df["resultado_real"] == "posible_candidato")
        & (df["resultado_sistema"] == "no_candidato")
    ]

    print("\n=== FALSOS DESCARTES DE CANDIDATOS ===")
    print(f"Cantidad: {len(false_dismissals)}")
    print(false_dismissals[["nota_id", "resultado_real", "resultado_sistema"]].to_string(index=False))

    # 8. Notas clasificadas incorrectamente
    errors = df[
        df["resultado_real"] != df["resultado_sistema"]
    ]

    print("\n=== CLASIFICACIONES INCORRECTAS ===")
    if errors.empty:
        print("No se encontraron diferencias.")
    else:
        print(
            errors[
                ["nota_id", "resultado_real", "resultado_sistema"]
            ].to_string(index=False)
        )

    # 9. Comprobaciones de aceptación CA4 y CA5
    print("\n=== CASOS DE ACEPTACIÓN ===")

    note_025 = df[df["nota_id"] == "NOTA-025"].iloc[0]
    note_028 = df[df["nota_id"] == "NOTA-028"].iloc[0]

    hba1c_025 = extract_hba1c(
        notes.loc[notes["nota_id"] == "NOTA-025", "texto"].iloc[0]
    )

    insulin_028 = extract_insulin(
        notes.loc[notes["nota_id"] == "NOTA-028", "texto"].iloc[0]
    )

    print(
        "CA4 - NOTA-025:",
        f"HbA1c={hba1c_025['estado']},",
        f"resultado={note_025['resultado_sistema']}",
    )

    print(
        "CA5 - NOTA-028:",
        f"Insulina={insulin_028['valor']},",
        f"resultado={note_028['resultado_sistema']}",
    )


if __name__ == "__main__":
    main()
