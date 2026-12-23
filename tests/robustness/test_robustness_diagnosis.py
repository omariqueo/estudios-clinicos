from src.extractor import extract_diagnosis


def test_robustness_diagnosis_abbreviation_dm2():
    result = extract_diagnosis(
        "Paciente con DM2 diagnosticada en 2019."
    )

    assert result["valor"]["tipo"] == 2
    assert result["valor"]["codigo_cie10"] == "E11"


def test_robustness_diagnosis_abbreviation_dmt2():
    result = extract_diagnosis(
        "Paciente con antecedente de DMT2."
    )

    assert result["valor"]["tipo"] == 2
    assert result["valor"]["codigo_cie10"] == "E11"


def test_robustness_diagnosis_abbreviation_dm_type_2():
    result = extract_diagnosis(
        "Paciente presenta DM tipo 2."
    )

    assert result["valor"]["tipo"] == 2
    assert result["valor"]["codigo_cie10"] == "E11"


def test_robustness_diagnosis_explicit_negation():
    result = extract_diagnosis(
        "Paciente niega tener diabetes mellitus tipo 2."
    )

    assert result["valor"] is None


def test_robustness_diagnosis_family_history():
    result = extract_diagnosis(
        "Madre con diabetes mellitus tipo 2."
    )

    assert result["valor"] is None


def test_robustness_diagnosis_suspected():
    result = extract_diagnosis(
        "Se sospecha diabetes mellitus tipo 2."
    )

    assert result["valor"] is None


def test_robustness_diagnosis_numeric_date():
    result = extract_diagnosis(
        "Diabetes mellitus tipo 2 diagnosticada el 15/04/2019."
    )

    assert result["valor"]["fecha"] == {
        "mes": 4,
        "año": 2019
    }
