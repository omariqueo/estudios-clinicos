
from src.data_loader import load_notes
from src.anonymizer import anonymize_notes
from src.extractor import extract_insulin


def main():
    notes = anonymize_notes(load_notes())

    results = []

    for _, row in notes.iterrows():
        result = extract_insulin(row["texto"])

        results.append({
            "nota_id": row["nota_id"],
            "insulina": result["valor"],
            "estado": result["estado"],
            "evidencia": result["evidencia"]
        })

    for result in results:
        print(
            f"{result['nota_id']} | "
            f"Valor: {result['insulina']} | "
            f"Estado: {result['estado']} | "
            f"Evidencia: {result['evidencia']}"
        )


if __name__ == "__main__":
    main()
