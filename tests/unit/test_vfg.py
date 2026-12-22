import pytest

from src.extractor import extract_vfg


def test_extract_vfg_integer():
    result = extract_vfg("Función renal: VFG 93 mL/min.")

    assert result["valor"] == 93.0
    assert result["evidencia"] == "VFG 93 mL/min"


def test_extract_vfg_decimal_with_point():
    result = extract_vfg("VFG 29.5 mL/min.")

    assert result["valor"] == 29.5
    assert result["evidencia"] == "VFG 29.5 mL/min"


def test_extract_vfg_decimal_with_comma():
    result = extract_vfg("VFG 29,5 mL/min.")

    assert result["valor"] == 29.5
    assert result["evidencia"] == "VFG 29,5 mL/min"


def test_extract_vfg_estimated():
    result = extract_vfg("VFG estimada 91 mL/min.")

    assert result["valor"] == 91.0
    assert result["evidencia"] == "VFG estimada 91 mL/min"


def test_extract_vfg_without_unit():
    result = extract_vfg("VFG 93.")

    assert result["valor"] == 93.0
    assert result["evidencia"] == "VFG 93"


def test_extract_vfg_lowercase():
    result = extract_vfg("vfg estimada 85 ml/min.")

    assert result["valor"] == 85.0
    assert result["evidencia"] == "vfg estimada 85 ml/min"


def test_extract_vfg_missing():
    result = extract_vfg("Paciente acude a control médico.")

    assert result["valor"] is None
    assert result["estado"] == "sin_info"
    assert result["evidencia"] is None
