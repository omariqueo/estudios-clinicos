from src.extractor import extract_age


def test_extract_age_standard():
    result = extract_age("Paciente hombre de 50 años.")

    assert result["valor"] == 50
    assert result["evidencia"] == "de 50 años"


def test_extract_age_without_de():
    result = extract_age("Paciente, 65 años, acude a control.")

    assert result["valor"] == 65
    assert result["evidencia"] == "65 años"


def test_extract_age_female():
    result = extract_age("Paciente mujer de 42 años.")

    assert result["valor"] == 42
    assert result["evidencia"] == "de 42 años"


def test_extract_age_one_digit():
    result = extract_age("Paciente de 9 años.")

    assert result["valor"] == 9
    assert result["evidencia"] == "de 9 años"


def test_extract_age_three_digits():
    result = extract_age("Paciente de 100 años.")

    assert result["valor"] == 100
    assert result["evidencia"] == "de 100 años"


def test_extract_age_uppercase():
    result = extract_age("Paciente de 50 AÑOS.")

    assert result["valor"] == 50
    assert result["evidencia"] == "de 50 AÑOS"


def test_extract_age_missing():
    result = extract_age("Paciente acude a control médico.")

    assert result["valor"] is None
    assert result["estado"] == "sin_info"
    assert result["evidencia"] is None
