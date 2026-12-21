
from src.data_loader import load_notes
from src.anonymizer import anonymize_notes


def main():
    notes = anonymize_notes(load_notes())

    for _, row in notes.iterrows():
        text = row["texto"]

        if "estudio" in text.lower():
            print(f"\n{row['nota_id']}:")
            print(text)


if __name__ == "__main__":
    main()
