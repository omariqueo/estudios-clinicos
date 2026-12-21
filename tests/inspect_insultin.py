from src.data_loader import load_notes
from src.anonymizer import anonymize_notes


def main():
    # 1. Cargar y anonimizar las notas
    notes = load_notes()
    anonymized_notes = anonymize_notes(notes)

    # 2. Buscar notas que mencionen insulina
    insulin_notes = anonymized_notes[
        anonymized_notes["texto"].str.contains(
            "insulina",
            case=False,
            na=False
        )
    ]

    print("=== NOTAS CON MENCIONES DE INSULINA ===")
    print(f"Total encontradas: {len(insulin_notes)}")

    for _, row in insulin_notes.iterrows():
        print(f"\n{row['nota_id']}:")
        print(row["texto"])

    # 3. Mostrar casos relevantes de control
    control_ids = [
        "NOTA-015",
        "NOTA-019",
        "NOTA-028",
        "NOTA-034",
        "NOTA-055"
    ]

    print("\n=== CASOS DE CONTROL ===")

    for _, row in anonymized_notes[
        anonymized_notes["nota_id"].isin(control_ids)
    ].iterrows():
        print(f"\n{row['nota_id']}:")
        print(row["texto"])


if __name__ == "__main__":
    main()
