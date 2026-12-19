from src.extractor import (
    extract_age,
    extract_hba1c,
    extract_vfg
)


def main():
    sample = (
        "Paciente hombre de 50 años. "
        "Exámenes recientes: HbA1c 9,1 %. "
        "Función renal: VFG estimada 93 mL/min."
    )

    print("=== PRUEBA DE EXTRACCIÓN ===")

    print("\nEdad:")
    print(extract_age(sample))

    print("\nHbA1c:")
    print(extract_hba1c(sample))

    print("\nVFG:")
    print(extract_vfg(sample))

    print("\n=== PRUEBA SIN INFORMACIÓN ===")

    empty_sample = "Paciente acude a control médico."

    print("\nEdad:")
    print(extract_age(empty_sample))

    print("\nHbA1c:")
    print(extract_hba1c(empty_sample))

    print("\nVFG:")
    print(extract_vfg(empty_sample))


if __name__ == "__main__":
    main()
