from src.extractor import extract_other_study


def test_extract_other_study_current():
    result = extract_other_study(
        "Paciente participa actualmente en el estudio EST-01."
    )

    assert result["valor"] == {"estado": "actual"}
    assert result["evidencia"] == (
        "participa actualmente en el estudio EST-01"
    )


def test_extract_other_study_current_without_code():
    result = extract_other_study(
        "Paciente participa actualmente en el estudio."
    )

    assert result["valor"] == {"estado": "actual"}
    assert result["evidencia"] == (
        "participa actualmente en el estudio"
    )


def test_extract_other_study_no_participation():
    result = extract_other_study(
        "Paciente no participa en otros estudios clínicos."
    )

    assert result["valor"] == {"estado": "no_participa"}
    assert result["evidencia"] == (
        "no participa en otros estudios clínicos"
    )


def test_extract_other_study_finished_january():
    result = extract_other_study(
        "Participó en un estudio que terminó en enero de 2025."
    )

    assert result["valor"] == {
        "estado": "finalizado",
        "fecha_termino": {"mes": 1, "año": 2025}
    }


def test_extract_other_study_finished_december():
    result = extract_other_study(
        "Participó en un estudio que terminó en diciembre de 2024."
    )

    assert result["valor"] == {
        "estado": "finalizado",
        "fecha_termino": {"mes": 12, "año": 2024}
    }


def test_extract_other_study_case_insensitive():
    result = extract_other_study(
        "PARTICIPA ACTUALMENTE EN EL ESTUDIO EST-01."
    )

    assert result["valor"] == {"estado": "actual"}
    assert result["evidencia"] == (
        "PARTICIPA ACTUALMENTE EN EL ESTUDIO EST-01"
    )


def test_extract_other_study_contradictory_current_and_negative():
    result = extract_other_study(
        "Participa actualmente en el estudio EST-01, "
        "pero no participa en otros estudios clínicos."
    )

    assert result["valor"] is None
    assert result["estado"] == "sin_info"
    assert result["evidencia"] is None


def test_extract_other_study_contradictory_current_and_finished():
    result = extract_other_study(
        "Participa actualmente en el estudio EST-01. "
        "Participó en un estudio que terminó en enero de 2025."
    )

    assert result["valor"] is None
    assert result["estado"] == "sin_info"
    assert result["evidencia"] is None


def test_extract_other_study_missing():
    result = extract_other_study(
        "Paciente acude a control médico."
    )

    assert result["valor"] is None
    assert result["estado"] == "sin_info"
    assert result["evidencia"] is None


def test_extract_other_study_empty_text():
    result = extract_other_study("")

    assert result["valor"] is None
    assert result["estado"] == "sin_info"
    assert result["evidencia"] is None
