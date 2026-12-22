
from src.data_loader import load_notes
from src.anonymizer import anonymize_notes
from src.extractor import extract_pregnancy


def main():
    notes = anonymize_notes(load_notes())

    results = []

    for _, row in notes.iterrows():
        result = extract_pregnancy(row["texto"])

        results.append({
            "nota_id": row["nota_id"],
            "embarazo": result["valor"],
            "estado": result["estado"],
            "evidencia": result["evidencia"]
        })

    for result in results:
        print(
            f"{result['nota_id']} | "
            f"Valor: {result['embarazo']} | "
            f"Estado: {result['estado']} | "
            f"Evidencia: {result['evidencia']}"
        )


if __name__ == "__main__":
    main()
