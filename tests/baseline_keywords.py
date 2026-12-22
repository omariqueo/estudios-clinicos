import pandas as pd
import re

from src.data_loader import load_notes, load_labels
from src.anonymizer import anonymize_notes


def classify_by_keywords(text):
    """
    Baseline sencillo basado en búsqueda de palabras clave.
    No realiza extracción estructurada ni interpreta fechas.
    """

    text = text.lower()

    # Inclusión: edad
    age_match = re.search(r"\b(\d{1,3})\s+años\b", text)
    if not age_match:
        return "revisar"

    age = int(age_match.group(1))
    if age < 40 or age > 75:
        return "no_candidato"

    # Inclusión: diabetes tipo 2
    if not re.search(r"diabetes\s+mellitus\s+tipo\s*2", text):
        return "no_candidato"

    # Inclusión: HbA1c
    hba1c_match = re.search(
        r"hba1c\s*[:=]?\s*(\d{1,2}(?:[,.]\d+)?)\s*%",
        text
    )

    if not hba1c_match:
        return "revisar"

    hba1c = float(hba1c_match.group(1).replace(",", "."))
    if hba1c < 7.5 or hba1c > 10.0:
        return "no_candidato"

    # Exclusión: embarazo
    if "cursa embarazo" in text:
        return "no_candidato"

    # Exclusión: insuficiencia renal
    vfg_match = re.search(
        r"\bvfg\b(?:\s+estimada)?\s*[:=]?\s*(\d+(?:[,.]\d+)?)",
        text
    )

    if not vfg_match:
        return "revisar"

    vfg = float(vfg_match.group(1).replace(",", "."))
    if vfg < 30:
        return "no_candidato"

    # Exclusión: insulina
    if re.search(r"\binsulina\b", text):
        return "no_candidato"

    # Exclusión: otro estudio
    if "participa actualmente en el estudio" in text:
        return "no_candidato"

    if "participó en un estudio que terminó" in text:
        return "revisar"

    if "no participa en otros estudios clínicos" not in text:
        return "revisar"

    return "posible_candidato"


def main():
    # Cargar y anonimizar las notas
    notes = anonymize_notes(load_notes())
    labels = load_labels()

    # Aplicar baseline a todas las notas
    predictions = []

    for _, row in notes.iterrows():
        predictions.append({
            "nota_id": row["nota_id"],
            "resultado_baseline": classify_by_keywords(row["texto"])
        })

    predictions = pd.DataFrame(predictions)

    # Evaluar solamente las 30 notas etiquetadas
    df = labels.merge(
        predictions,
        on="nota_id",
        how="left",
        validate="one_to_one"
    )

    df["resultado_real"] = df["resultado"].replace({
        "candidato": "posible_candidato"
    })

    if df["resultado_baseline"].isna().any():
        raise ValueError("Hay notas sin predicción del baseline.")

    # Exactitud
    accuracy = (
        df["resultado_real"] == df["resultado_baseline"]
    ).mean()

    print("\n=== BASELINE: REGLA DE PALABRAS CLAVE ===")
    print(f"Notas evaluadas: {len(df)}")
    print(f"Exactitud: {accuracy:.3f}")

    # Matriz de confusión
    print("\n=== MATRIZ DE CONFUSIÓN ===")

    matrix = pd.crosstab(
        df["resultado_real"],
        df["resultado_baseline"],
        rownames=["Real"],
        colnames=["Baseline"]
    )

    print(matrix)

    # Macro-F1
    classes = [
        "posible_candidato",
        "no_candidato",
        "revisar"
    ]

    f1_scores = []

    print("\n=== MÉTRICAS POR CLASE ===")

    for label in classes:
        tp = (
            (df["resultado_real"] == label)
            & (df["resultado_baseline"] == label)
        ).sum()

        fp = (
            (df["resultado_real"] != label)
            & (df["resultado_baseline"] == label)
        ).sum()

        fn = (
            (df["resultado_real"] == label)
            & (df["resultado_baseline"] != label)
        ).sum()

        precision = tp / (tp + fp) if tp + fp else 0
        recall = tp / (tp + fn) if tp + fn else 0

        f1 = (
            2 * precision * recall / (precision + recall)
            if precision + recall else 0
        )

        f1_scores.append(f1)

        print(
            f"{label}: "
            f"Precision={precision:.3f}, "
            f"Recall={recall:.3f}, "
            f"F1={f1:.3f}"
        )

    print(f"\nMacro-F1: {sum(f1_scores) / len(f1_scores):.3f}")

    # Errores
    errors = df[
        df["resultado_real"] != df["resultado_baseline"]
    ]

    print("\n=== ERRORES DEL BASELINE ===")

    if errors.empty:
        print("No se encontraron errores.")
    else:
        print(
            errors[
                ["nota_id", "resultado_real", "resultado_baseline"]
            ].to_string(index=False)
        )


if __name__ == "__main__":
    main()
