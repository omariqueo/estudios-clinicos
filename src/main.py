from data_loader import load_notes, load_labels


def main():
    notes = load_notes()
    labels = load_labels()

    print("=== DATOS CARGADOS CORRECTAMENTE ===")

    print(f"\nCantidad de notas: {len(notes)}")
    print(f"Cantidad de etiquetas: {len(labels)}")

    print("\nColumnas de las notas:")
    print(notes.columns.tolist())

    print("\nDistribución de resultados esperados:")
    print(labels["resultado"].value_counts())

    print("\nPrimeras tres notas (solo identificadores):")
    print(notes[["nota_id", "paciente_id"]].head(3))


if __name__ == "__main__":
    main()
