
from src.data_loader import load_notes
from src.anonymizer import anonymize_notes
from src.extractor import extract_other_study


def main():
    notes = anonymize_notes(load_notes())

    for _, row in notes.iterrows():
        result = extract_other_study(row["texto"])

        if result["estado"] == "encontrado":
            print(
                f'{row["nota_id"]}: '
                f'{result["valor"]} | '
                f'Evidencia: {result["evidencia"]}'
            )


if __name__ == "__main__":
    main()
