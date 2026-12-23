from src.extractor import extract_insulin


def test_extract_insulin_negative_currently():
    result = extract_insulin(
        "Paciente no utiliza insulina actualmente."
    )

    assert result["valor"] is False


def test_extract_insulin_suspended():
    result = extract_insulin(
        "Se suspendió el tratamiento con insulina."
    )

    assert result["valor"] is False


def test_extract_insulin_past_history():
    result = extract_insulin(
        "Paciente tiene antecedente de uso de insulina."
    )

    assert result["valor"] is None


def test_extract_insulin_past_use():
    result = extract_insulin(
        "Paciente usaba insulina anteriormente."
    )

    assert result["valor"] is None


def test_extract_insulin_ambiguous_negation():
    result = extract_insulin(
        "No se descarta el uso de insulina."
    )

    assert result["valor"] is None
