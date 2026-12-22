from src.extractor import extract_pregnancy


def test_extract_pregnancy_positive():
    result = extract_pregnancy("Paciente cursa embarazo.")

    assert result["valor"] is True
    assert result["evidencia"] == "cursa embarazo"


def test_extract_pregnancy_with_weeks():
    result = extract_pregnancy("Paciente cursa embarazo de 20 semanas.")

    assert result["valor"] is True
    assert result["evidencia"] == "cursa embarazo de 20 semanas"


def test_extract_pregnancy_one_week():
    result = extract_pregnancy("Paciente cursa embarazo de 1 semana.")

    assert result["valor"] is True
    assert result["evidencia"] == "cursa embarazo de 1 semana"


def test_extract_pregnancy_negative():
    result = extract_pregnancy("Test de embarazo negativo.")

    assert result["valor"] is False
    assert result["evidencia"] == "Test de embarazo negativo"


def test_extract_pregnancy_case_insensitive():
    result = extract_pregnancy("PACIENTE CURSA EMBARAZO.")

    assert result["valor"] is True
    assert result["evidencia"] == "CURSA EMBARAZO"


def test_extract_pregnancy_contradictory_evidence():
    result = extract_pregnancy(
        "Paciente cursa embarazo, pero test de embarazo negativo."
    )

    assert result["valor"] is None
    assert result["estado"] == "sin_info"
    assert result["evidencia"] is None


def test_extract_pregnancy_missing():
    result = extract_pregnancy("Paciente acude a control médico.")

    assert result["valor"] is None
    assert result["estado"] == "sin_info"
    assert result["evidencia"] is None


def test_extract_pregnancy_empty_text():
    result = extract_pregnancy("")

    assert result["valor"] is None
    assert result["estado"] == "sin_info"
    assert result["evidencia"] is None
