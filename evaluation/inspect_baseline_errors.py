from src.data_loader import load_notes
from src.anonymizer import anonymize_notes

from evaluation.evaluate_baseline import classify_by_keywords

notes = anonymize_notes(load_notes())

target_ids = ["NOTA-003", "NOTA-015", "NOTA-019"]

for _, row in notes[notes["nota_id"].isin(target_ids)].iterrows():
    text = row["texto"]

    print(f"\n{'=' * 60}")
    print(f"NOTA: {row['nota_id']}")
    print(f"RESULTADO BASELINE: {classify_by_keywords(text)}")
    print("\nTEXTO:")
    print(text)
