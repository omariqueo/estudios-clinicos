from src.extractor import extract_diagnosis


def test_extract_diagnosis_type_2_with_month_and_year():
    result = extract_diagnosis(
        "Diabetes mellitus tipo 2 diagnosticada en abril de 2019."
    )

    assert result["valor"]["tipo"] == 2
    assert result["valor"]["codigo_cie10"] == "E11"
    assert result["valor"]["fecha"] == {"mes": 4, "año": 2019}
    assert result["evidencia"] == (
        "Diabetes mellitus tipo 2 diagnosticada en abril de 2019"
    )


def test_extract_diagnosis_type_1():
    result = extract_diagnosis(
        "Paciente con diabetes mellitus tipo 1."
    )

    assert result["valor"]["tipo"] == 1
    assert result["valor"]["codigo_cie10"] == "E10"
    assert result["valor"]["fecha"] is None
    assert result["evidencia"] == "diabetes mellitus tipo 1"


def test_extract_diagnosis_with_diagnosticado():
    result = extract_diagnosis(
        "Diabetes mellitus tipo 2 diagnosticado en marzo de 2020."
    )

    assert result["valor"]["tipo"] == 2
    assert result["valor"]["codigo_cie10"] == "E11"
    assert result["valor"]["fecha"] == {"mes": 3, "año": 2020}


def test_extract_diagnosis_with_desde():
    result = extract_diagnosis(
        "Diabetes mellitus tipo 2 desde 2018."
    )

    assert result["valor"]["tipo"] == 2
    assert result["valor"]["codigo_cie10"] == "E11"
    assert result["valor"]["fecha"] == {"mes": None, "año": 2018}


def test_extract_diagnosis_with_year_only():
    result = extract_diagnosis(
        "Diabetes mellitus tipo 2 diagnosticada en 2019."
    )

    assert result["valor"]["tipo"] == 2
    assert result["valor"]["codigo_cie10"] == "E11"
    assert result["valor"]["fecha"] == {"mes": None, "año": 2019}


def test_extract_diagnosis_month_case_insensitive():
    result = extract_diagnosis(
        "Diabetes mellitus tipo 2 diagnosticada en DICIEMBRE de 2021."
    )

    assert result["valor"]["tipo"] == 2
    assert result["valor"]["codigo_cie10"] == "E11"
    assert result["valor"]["fecha"] == {"mes": 12, "año": 2021}


def test_extract_diagnosis_without_date():
    result = extract_diagnosis(
        "Paciente con diabetes mellitus tipo 2."
    )

    assert result["valor"]["tipo"] == 2
    assert result["valor"]["codigo_cie10"] == "E11"
    assert result["valor"]["fecha"] is None
    assert result["evidencia"] == "diabetes mellitus tipo 2"


def test_extract_diagnosis_missing():
    result = extract_diagnosis(
        "Paciente acude a control médico."
    )

    assert result["valor"] is None
    assert result["estado"] == "sin_info"
    assert result["evidencia"] is None
