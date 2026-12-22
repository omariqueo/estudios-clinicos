from src.data_loader import load_notes
from src.anonymizer import anonymize_notes, PATTERNS

from src.extractor import (
    extract_age,
    extract_hba1c,
    extract_vfg,
    extract_diagnosis,
    extract_insulin,
    extract_pregnancy,
    extract_other_study,
)


EXTRACTORS = {
    "edad": extract_age,
    "hba1c": extract_hba1c,
    "vfg": extract_vfg,
    "diagnostico": extract_diagnosis,
    "insulina": extract_insulin,
    "embarazo": extract_pregnancy,
    "otro_estudio": extract_other_study,
}


def contains_pii(text):
    """Detecta coincidencias con los patrones del anonimizador."""
    if not isinstance(text, str):
        return False

    return any(
        pattern.search(text)
        for pattern in PATTERNS.values()
    )


def main():
    # 1. Cargar notas originales y anonimizar
    original_notes = load_notes()
    anonymized_notes = anonymize_notes(original_notes)

    print("=" * 60)
    print("AUDITORÍA DE PRIVACIDAD Y EVIDENCIAS")
    print("=" * 60)

    # 2. Verificar que las notas originales contienen los
    # datos detectables que esperamos anonimizar.
    original_with_pii = sum(
        contains_pii(text)
        for text in original_notes["texto"]
    )

    anonymized_with_pii = sum(
        contains_pii(text)
        for text in anonymized_notes["texto"]
    )

    print("\n1. PRIVACIDAD")
    print("-" * 60)
    print(f"Notas originales con PII detectable: {original_with_pii}")
    print(f"Notas anonimizadas con PII detectable: {anonymized_with_pii}")

    privacy_failures = []

    for _, row in anonymized_notes.iterrows():
        if contains_pii(row["texto"]):
            privacy_failures.append(row["nota_id"])

    print(f"Notas que aún contienen PII detectable: {len(privacy_failures)}")

    if privacy_failures:
        print("NOTAS CON PROBLEMAS:", ", ".join(privacy_failures))
    else:
        print("Resultado: no se detectó PII en las notas anonimizadas.")

    # 3. Extraer evidencias y comprobar que sean literales
    print("\n2. EVIDENCIAS")
    print("-" * 60)

    total_evidences = 0
    valid_evidences = 0
    invalid_evidences = []
    evidence_with_pii = []

    for _, row in anonymized_notes.iterrows():
        note_id = row["nota_id"]
        text = row["texto"]

        for field, extractor in EXTRACTORS.items():
            result = extractor(text)

            if result["estado"] != "encontrado":
                continue

            evidence = result["evidencia"]
            total_evidences += 1

            if not evidence:
                invalid_evidences.append(
                    (note_id, field, "Evidencia vacía")
                )
                continue

            if evidence in text:
                valid_evidences += 1
            else:
                invalid_evidences.append(
                    (note_id, field, evidence)
                )

            if contains_pii(evidence):
                evidence_with_pii.append(
                    (note_id, field, evidence)
                )

    print(f"Evidencias examinadas: {total_evidences}")
    print(f"Evidencias literales: {valid_evidences}")
    print(f"Evidencias no literales o vacías: {len(invalid_evidences)}")
    print(f"Evidencias con PII detectable: {len(evidence_with_pii)}")

    if invalid_evidences:
        print("\nEVIDENCIAS CON PROBLEMAS:")
        for note_id, field, evidence in invalid_evidences:
            print(f"- {note_id} | {field} | {evidence}")

    if evidence_with_pii:
        print("\nEVIDENCIAS CON POSIBLE PII:")
        for note_id, field, evidence in evidence_with_pii:
            print(f"- {note_id} | {field} | {evidence}")

    # 4. Resumen
    print("\n3. RESUMEN")
    print("-" * 60)

    privacy_ok = (
        original_with_pii == 10
        and anonymized_with_pii == 0
    )
    evidence_ok = (
        total_evidences > 0
        and valid_evidences == total_evidences
        and len(evidence_with_pii) == 0
    )

    print(f"CA3 - Privacidad: {'OK' if privacy_ok else 'REVISAR'}")
    print(f"CA2 - Evidencias: {'OK' if evidence_ok else 'REVISAR'}")

    print("\nNota: esta auditoría verifica los patrones definidos "
          "por el anonimizador; no garantiza detectar toda forma "
          "posible de información personal.")


if __name__ == "__main__":
    main()
