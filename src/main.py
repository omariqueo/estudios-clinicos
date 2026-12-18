from data_loader import load_notes, load_labels
from anonymizer import anonymize_notes, PATTERNS


def main():
    notes = load_notes()
    labels = load_labels()

    anonymized_notes = anonymize_notes(notes)

    print("=== RESUMEN DE ANONIMIZACIÓN ===")

    detected_notes = set()

    for category, pattern in PATTERNS.items():
        matching_ids = notes.loc[
            notes["texto"].apply(
                lambda text: bool(pattern.search(str(text)))
            ),
            "nota_id"
        ]

        detected_notes.update(matching_ids)

        print(f"\n{category.upper()}")
        print(f"Notas detectadas: {len(matching_ids)}")
        print(f"Identificadores: {matching_ids.tolist()}")

    print("\n=== RESUMEN GENERAL ===")
    print(f"Notas originales: {len(notes)}")
    print(f"Notas con alguna detección: {len(detected_notes)}")

    # Comprobar si quedan coincidencias de los patrones
    # después de aplicar la anonimización.
    print("\n=== COMPROBACIÓN POST-ANONIMIZACIÓN ===")

    for category, pattern in PATTERNS.items():
        remaining = anonymized_notes["texto"].apply(
            lambda text: bool(pattern.search(str(text)))
        ).sum()

        print(f"{category}: {remaining} coincidencias restantes")


if __name__ == "__main__":
    main()
