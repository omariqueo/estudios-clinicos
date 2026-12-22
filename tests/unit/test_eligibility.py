
import pytest

from src.eligibility import (
    evaluate_age,
    evaluate_diagnosis,
    evaluate_hba1c,
    evaluate_renal,
    evaluate_insulin,
    evaluate_pregnancy,
    evaluate_other_study,
    classify_eligibility
)


# --------------------------------------------------
# FUNCIONES AUXILIARES
# --------------------------------------------------

def extraction_result(value, evidence="Evidencia de prueba"):
    return {
        "valor": value,
        "estado": "encontrado",
        "evidencia": evidence
    }


def missing_result():
    return {
        "valor": None,
        "estado": "sin_info",
        "evidencia": None
    }


def criterion_result(status):
    return {
        "estado": status,
        "evidencia": None
    }


# --------------------------------------------------
# EDAD
# --------------------------------------------------

@pytest.mark.parametrize("age", [40, 50, 75])
def test_evaluate_age_within_range(age):
    result = evaluate_age(extraction_result(age))

    assert result["estado"] == "cumple"


@pytest.mark.parametrize("age", [39, 76])
def test_evaluate_age_outside_range(age):
    result = evaluate_age(extraction_result(age))

    assert result["estado"] == "no_cumple"


def test_evaluate_age_missing():
    result = evaluate_age(missing_result())

    assert result["estado"] == "sin_info"


# --------------------------------------------------
# DIAGNÓSTICO
# --------------------------------------------------

def test_evaluate_diagnosis_type_2_old_enough():
    result = evaluate_diagnosis(
        extraction_result({
            "tipo": 2,
            "fecha": {"mes": 4, "año": 2019}
        })
    )

    assert result["estado"] == "cumple"


def test_evaluate_diagnosis_type_1():
    result = evaluate_diagnosis(
        extraction_result({
            "tipo": 1,
            "fecha": {"mes": 4, "año": 2019}
        })
    )

    assert result["estado"] == "no_cumple"


def test_evaluate_diagnosis_without_date():
    result = evaluate_diagnosis(
        extraction_result({
            "tipo": 2,
            "fecha": None
        })
    )

    assert result["estado"] == "sin_info"


def test_evaluate_diagnosis_december_2025():
    result = evaluate_diagnosis(
        extraction_result({
            "tipo": 2,
            "fecha": {"mes": 12, "año": 2025}
        })
    )

    assert result["estado"] == "sin_info"


def test_evaluate_diagnosis_november_2025():
    result = evaluate_diagnosis(
        extraction_result({
            "tipo": 2,
            "fecha": {"mes": 11, "año": 2025}
        })
    )

    assert result["estado"] == "cumple"


def test_evaluate_diagnosis_january_2026():
    result = evaluate_diagnosis(
        extraction_result({
            "tipo": 2,
            "fecha": {"mes": 1, "año": 2026}
        })
    )

    assert result["estado"] == "no_cumple"


def test_evaluate_diagnosis_year_only_before_limit():
    result = evaluate_diagnosis(
        extraction_result({
            "tipo": 2,
            "fecha": {"mes": None, "año": 2024}
        })
    )

    assert result["estado"] == "cumple"


def test_evaluate_diagnosis_year_only_at_limit():
    result = evaluate_diagnosis(
        extraction_result({
            "tipo": 2,
            "fecha": {"mes": None, "año": 2025}
        })
    )

    assert result["estado"] == "sin_info"


def test_evaluate_diagnosis_missing():
    result = evaluate_diagnosis(missing_result())

    assert result["estado"] == "sin_info"


# --------------------------------------------------
# HBA1C
# --------------------------------------------------

@pytest.mark.parametrize("value", [7.5, 8.5, 10.0])
def test_evaluate_hba1c_within_range(value):
    result = evaluate_hba1c(extraction_result(value))

    assert result["estado"] == "cumple"


@pytest.mark.parametrize("value", [7.4, 10.1])
def test_evaluate_hba1c_outside_range(value):
    result = evaluate_hba1c(extraction_result(value))

    assert result["estado"] == "no_cumple"


def test_evaluate_hba1c_missing():
    result = evaluate_hba1c(missing_result())

    assert result["estado"] == "sin_info"


# --------------------------------------------------
# FUNCIÓN RENAL
# --------------------------------------------------

@pytest.mark.parametrize("vfg", [10, 20, 29.9])
def test_evaluate_renal_exclusion_activated(vfg):
    result = evaluate_renal(extraction_result(vfg))

    assert result["estado"] == "cumple"


@pytest.mark.parametrize("vfg", [30, 45, 90])
def test_evaluate_renal_exclusion_not_activated(vfg):
    result = evaluate_renal(extraction_result(vfg))

    assert result["estado"] == "no_cumple"


def test_evaluate_renal_missing():
    result = evaluate_renal(missing_result())

    assert result["estado"] == "sin_info"


# --------------------------------------------------
# INSULINA
# --------------------------------------------------

def test_evaluate_insulin_positive():
    result = evaluate_insulin(extraction_result(True))

    assert result["estado"] == "cumple"


def test_evaluate_insulin_negative():
    result = evaluate_insulin(extraction_result(False))

    assert result["estado"] == "no_cumple"


def test_evaluate_insulin_missing():
    result = evaluate_insulin(missing_result())

    assert result["estado"] == "sin_info"


# --------------------------------------------------
# EMBARAZO
# --------------------------------------------------

def test_evaluate_pregnancy_man():
    result = evaluate_pregnancy(
        extraction_result(True),
        extraction_result(30),
        sex_code=1
    )

    assert result["estado"] == "no_aplica"


def test_evaluate_pregnancy_woman_under_50_positive():
    result = evaluate_pregnancy(
        extraction_result(True),
        extraction_result(35),
        sex_code=2
    )

    assert result["estado"] == "cumple"


def test_evaluate_pregnancy_woman_under_50_negative():
    result = evaluate_pregnancy(
        extraction_result(False),
        extraction_result(35),
        sex_code=2
    )

    assert result["estado"] == "no_cumple"


def test_evaluate_pregnancy_woman_age_50():
    result = evaluate_pregnancy(
        extraction_result(True),
        extraction_result(50),
        sex_code=2
    )

    assert result["estado"] == "cumple"


def test_evaluate_pregnancy_woman_over_50():
    result = evaluate_pregnancy(
        extraction_result(True),
        extraction_result(51),
        sex_code=2
    )

    assert result["estado"] == "no_aplica"


def test_evaluate_pregnancy_woman_missing_age_and_positive_pregnancy():
    result = evaluate_pregnancy(
        extraction_result(True),
        missing_result(),
        sex_code=2
    )

    assert result["estado"] == "sin_info"


def test_evaluate_pregnancy_woman_missing_information():
    result = evaluate_pregnancy(
        missing_result(),
        extraction_result(35),
        sex_code=2
    )

    assert result["estado"] == "sin_info"


def test_evaluate_pregnancy_unknown_sex():
    result = evaluate_pregnancy(
        extraction_result(False),
        extraction_result(35),
        sex_code=None
    )

    assert result["estado"] == "sin_info"


# --------------------------------------------------
# OTROS ESTUDIOS CLÍNICOS
# --------------------------------------------------

def test_evaluate_other_study_current():
    result = evaluate_other_study(
        extraction_result({"estado": "actual"})
    )

    assert result["estado"] == "cumple"


def test_evaluate_other_study_no_participation():
    result = evaluate_other_study(
        extraction_result({"estado": "no_participa"})
    )

    assert result["estado"] == "no_cumple"


def test_evaluate_other_study_finished_july_2026():
    result = evaluate_other_study(
        extraction_result({
            "estado": "finalizado",
            "fecha_termino": {"mes": 7, "año": 2026}
        })
    )

    assert result["estado"] == "cumple"


def test_evaluate_other_study_finished_may_2026():
    result = evaluate_other_study(
        extraction_result({
            "estado": "finalizado",
            "fecha_termino": {"mes": 5, "año": 2026}
        })
    )

    assert result["estado"] == "no_cumple"


def test_evaluate_other_study_finished_june_2026():
    result = evaluate_other_study(
        extraction_result({
            "estado": "finalizado",
            "fecha_termino": {"mes": 6, "año": 2026}
        })
    )

    assert result["estado"] == "sin_info"


def test_evaluate_other_study_missing():
    result = evaluate_other_study(missing_result())

    assert result["estado"] == "sin_info"


# --------------------------------------------------
# CLASIFICACIÓN FINAL
# --------------------------------------------------

def test_classify_possible_candidate():
    inclusion = {
        "edad": criterion_result("cumple"),
        "diagnostico": criterion_result("cumple"),
        "hba1c": criterion_result("cumple")
    }

    exclusion = {
        "renal": criterion_result("no_cumple"),
        "insulina": criterion_result("no_cumple"),
        "embarazo": criterion_result("no_aplica"),
        "otros_estudios": criterion_result("no_cumple")
    }

    result = classify_eligibility(inclusion, exclusion)

    assert result == "posible_candidato"


def test_classify_no_candidate_due_to_inclusion():
    inclusion = {
        "edad": criterion_result("no_cumple"),
        "diagnostico": criterion_result("cumple"),
        "hba1c": criterion_result("cumple")
    }

    exclusion = {
        "renal": criterion_result("no_cumple")
    }

    result = classify_eligibility(inclusion, exclusion)

    assert result == "no_candidato"


def test_classify_no_candidate_due_to_exclusion():
    inclusion = {
        "edad": criterion_result("cumple"),
        "diagnostico": criterion_result("cumple"),
        "hba1c": criterion_result("cumple")
    }

    exclusion = {
        "insulina": criterion_result("cumple")
    }

    result = classify_eligibility(inclusion, exclusion)

    assert result == "no_candidato"


def test_classify_review_due_to_missing_inclusion():
    inclusion = {
        "edad": criterion_result("cumple"),
        "diagnostico": criterion_result("sin_info"),
        "hba1c": criterion_result("cumple")
    }

    exclusion = {
        "renal": criterion_result("no_cumple")
    }

    result = classify_eligibility(inclusion, exclusion)

    assert result == "revisar"


def test_classify_review_due_to_missing_exclusion():
    inclusion = {
        "edad": criterion_result("cumple"),
        "diagnostico": criterion_result("cumple"),
        "hba1c": criterion_result("cumple")
    }

    exclusion = {
        "renal": criterion_result("no_cumple"),
        "insulina": criterion_result("sin_info")
    }

    result = classify_eligibility(inclusion, exclusion)

    assert result == "revisar"


def test_classify_no_candidate_overrides_missing_information():
    inclusion = {
        "edad": criterion_result("sin_info"),
        "diagnostico": criterion_result("cumple"),
        "hba1c": criterion_result("cumple")
    }

    exclusion = {
        "renal": criterion_result("cumple")
    }

    result = classify_eligibility(inclusion, exclusion)

    assert result == "no_candidato"
