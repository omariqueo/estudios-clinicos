from src.extractor import extract_hba1c


def test_extract_hba1c_decimal_with_comma():
    result = extract_hba1c("HbA1c 9,1 %")

    assert result["valor"] == 9.1
    assert result["evidencia"] == "HbA1c 9,1 %"


def test_extract_hba1c_decimal_with_point():
    result = extract_hba1c("HbA1c 8.5%")

    assert result["valor"] == 8.5
    assert result["evidencia"] == "HbA1c 8.5%"


def test_extract_hba1c_with_colon():
    result = extract_hba1c("HbA1c: 7.5 %")

    assert result["valor"] == 7.5
    assert result["evidencia"] == "HbA1c: 7.5 %"


def test_extract_hba1c_with_equals():
    result = extract_hba1c("HbA1c=8,2%")

    assert result["valor"] == 8.2
    assert result["evidencia"] == "HbA1c=8,2%"


def test_extract_hba1c_integer():
    result = extract_hba1c("HbA1c 9%")

    assert result["valor"] == 9.0
    assert result["evidencia"] == "HbA1c 9%"


def test_extract_hba1c_lowercase():
    result = extract_hba1c("hba1c 8,7 %")

    assert result["valor"] == 8.7
    assert result["evidencia"] == "hba1c 8,7 %"


def test_extract_hba1c_missing():
    result = extract_hba1c("Paciente acude a control médico.")

    assert result["valor"] is None
    assert result["estado"] == "sin_info"
    assert result["evidencia"] is None
