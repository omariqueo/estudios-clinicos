from src.extractor import extract_insulin


def test_extract_insulin_positive():
    result = extract_insulin("Paciente utiliza insulina diariamente.")

    assert result["valor"] is True
    assert result["evidencia"] == "insulina"


def test_extract_insulin_without_negation():
    result = extract_insulin("Paciente recibe tratamiento con insulina.")

    assert result["valor"] is True
    assert result["evidencia"] == "insulina"


def test_extract_insulin_negative_sin():
    result = extract_insulin("Paciente se encuentra sin insulina.")

    assert result["valor"] is False
    assert result["evidencia"] == "sin insulina"


def test_extract_insulin_negative_no_usa():
    result = extract_insulin("Paciente no usa insulina.")

    assert result["valor"] is False
    assert result["evidencia"] == "no usa insulina"


def test_extract_insulin_negative_no_utiliza():
    result = extract_insulin("Paciente no utiliza insulina.")

    assert result["valor"] is False
    assert result["evidencia"] == "no utiliza insulina"


def test_extract_insulin_negative_no_recibe():
    result = extract_insulin("Paciente no recibe insulina.")

    assert result["valor"] is False
    assert result["evidencia"] == "no recibe insulina"


def test_extract_insulin_case_insensitive():
    result = extract_insulin("Paciente NO USA INSULINA.")

    assert result["valor"] is False
    assert result["evidencia"] == "NO USA INSULINA"


def test_extract_insulin_missing():
    result = extract_insulin("Paciente utiliza metformina.")

    assert result["valor"] is None
    assert result["estado"] == "sin_info"
    assert result["evidencia"] is None


def test_extract_insulin_empty_text():
    result = extract_insulin("")

    assert result["valor"] is None
    assert result["estado"] == "sin_info"
    assert result["evidencia"] is None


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
