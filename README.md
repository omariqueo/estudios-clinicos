# Asistente de apoyo a la evaluación de elegibilidad para estudios clínicos

**Desafío técnico – Talento UC CHRISTUS**  
**Problema 3: Estudios clínicos — Aviso al médico de un posible candidato.**

## 1. Descripción

Este proyecto implementa un asistente que analiza notas clínicas ficticias para identificar pacientes que podrían cumplir los criterios de elegibilidad de un estudio clínico.

El sistema anonimiza información personal, extrae antecedentes clínicos, evalúa criterios de inclusión y exclusión y genera avisos para apoyar la revisión del personal médico.

La herramienta entrega una evaluación preliminar automatizada. No reemplaza el juicio clínico ni determina por sí sola la incorporación de un paciente a un estudio.

## 2. Arquitectura y flujo de procesamiento

Se implementó una arquitectura modular basada en procesamiento de texto, expresiones regulares y reglas determinísticas. Esta alternativa permite separar la extracción de información de la evaluación de elegibilidad, facilitando la trazabilidad, las pruebas y la validación de resultados.

### Flujo de procesamiento

1. **Carga de datos:** lectura y validación de las notas clínicas.
2. **Anonimización:** detección y reemplazo de información personal identificable.
3. **Extracción:** identificación de antecedentes clínicos y generación de evidencias textuales.
4. **Evaluación:** aplicación independiente de las reglas de inclusión y exclusión.
5. **Clasificación:** determinación del resultado de elegibilidad.
6. **Generación de avisos:** creación de mensajes asociados a códigos de paciente.
7. **Evaluación y auditoría:** comparación con etiquetas de referencia, evaluación de un baseline y revisión de privacidad y evidencias.

### Separación de responsabilidades

| Módulo | Responsabilidad |
|---|---|
| `data_loader.py` | Carga y validación estructural de los datos. |
| `anonymizer.py` | Anonimización de las notas clínicas. |
| `extractor.py` | Extracción de valores clínicos y evidencias, sin decidir elegibilidad (1). |
| `eligibility.py` | Evaluación de criterios y clasificación de elegibilidad. |
| `alerts.py` | Generación de códigos de paciente y avisos médicos. |
| `main.py` | Orquestación del flujo completo del sistema. |

(1) Incluye la identificación del tipo de diabetes, su fecha de diagnóstico cuando está disponible y su código CIE-10 (E11 para diabetes tipo 2).

### Modelo de priorización

El sistema considera tres resultados:

| Resultado | Condición |
|---|---|
| `no_candidato` | Incumple al menos un criterio de inclusión o presenta una condición de exclusión activa. |
| `revisar` | No existe un motivo definitivo para descartar, pero falta información para determinar la elegibilidad. |
| `posible_candidato` | Cumple todos los criterios de inclusión y no presenta exclusiones activas. |

La prioridad de decisión es:

1. Identificar incumplimientos definitivos de inclusión o exclusiones activas.
2. Si no existe un motivo definitivo de descarte, identificar información faltante.
3. Clasificar como posible candidato únicamente cuando todos los criterios aplicables pueden evaluarse favorablemente.

Esta priorización evita interpretar la ausencia de información como evidencia de que una condición no existe. Por ejemplo, no mencionar el uso de insulina no equivale a confirmar que el paciente no la utiliza.

## 3. Criterios de elegibilidad

Los criterios corresponden al estudio clínico ficticio EST-01.

### Inclusión

Todos los criterios deben cumplirse:

- Edad entre 40 y 75 años, inclusive.
- Diagnóstico de diabetes mellitus tipo 2 de al menos un año de antigüedad.
- HbA1c entre 7,5 % y 10,0 %, inclusive.

### Exclusión

La presencia de cualquiera de las siguientes condiciones descarta al paciente:

- Embarazo, cuando el criterio aplica.
- Insuficiencia renal grave (VFG inferior a 30 mL/min).
- Uso de insulina.
- Participación en otro estudio clínico dentro de los últimos seis meses.

Los criterios que dependen de fechas utilizan como referencia el 16 de diciembre de 2026. La aplicabilidad del criterio de embarazo considera el sexo biológico y la edad, de acuerdo con las reglas definidas para el estudio.

## 4. Validación de casos límite

Se revisaron situaciones que podían producir decisiones incorrectas si se utilizaban reglas basadas únicamente en coincidencias de palabras.

| Caso | Situación evaluada | Comportamiento esperado |
|---|---|---|
| NOTA-003 | La nota indica «Sin insulina». | Interpretar correctamente la negación. |
| NOTA-015 | Indica «No usa insulina», pero falta información sobre otros estudios. | Mantener la incertidumbre y clasificar como `revisar`. |
| NOTA-019 | No existe mención del uso de insulina. | No asumir ausencia de la condición; clasificar como `revisar`. |
| NOTA-025 | Falta información de HbA1c. | HbA1c `sin_info` y resultado `revisar`. |
| NOTA-028 | Existe evidencia de uso de insulina. | Activar la exclusión y clasificar como `no_candidato`. |

También se revisaron:

- Límites inclusivos de edad y HbA1c.
- Umbral de insuficiencia renal grave.
- Diferencia entre información explícitamente negativa e información ausente.
- Aplicabilidad del criterio de embarazo.
- Antigüedad del diagnóstico de diabetes.
- Fechas de finalización de otros estudios clínicos.

Las comprobaciones incluyeron pruebas unitarias, pruebas de integración, inspección de resultados y validación de casos específicos de aceptación.

## 5. Tecnologías y herramientas

- Python 3.13.
- pandas.
- Expresiones regulares (`re`).
- datetime.
- pytest.

La extracción y evaluación se realizan localmente mediante reglas y patrones definidos en Python. No se utiliza un modelo de lenguaje externo ni un servicio de inferencia pagado durante la ejecución.

## 6. Uso de herramientas de inteligencia artificial

Se utilizó ChatGPT como herramienta de apoyo durante el desarrollo, principalmente para:

- Explorar alternativas de arquitectura y separación de responsabilidades.
- Elaborar y revisar implementaciones de procesamiento de texto y reglas de elegibilidad.
- Analizar errores, identificar posibles inconsistencias y proponer casos de prueba.
- Revisar resultados de ejecución y explorar posibles mejoras.
- Mejorar la documentación técnica.

**Aspectos revisados y corregidos manualmente:**

- **Organización del código:** revisé la estructura del proyecto y ajusté la distribución de módulos y carpetas. Para ello, evalué alternativas de organización propuestas por la IA y definí las responsabilidades de cada componente, procurando mantener separadas las tareas de carga de datos, anonimización, extracción de información clínica, evaluación de criterios y generación de alertas.
- **Lógica de extracción y elegibilidad:** revisé que la extracción de antecedentes clínicos no tomara decisiones sobre la elegibilidad, dejando esa responsabilidad en el módulo correspondiente.
- **Interpretación de casos específicos:** revisé el tratamiento de negaciones, información faltante y situaciones ambiguas, contrastando el comportamiento implementado con el esperado.

Las decisiones sobre los criterios del estudio, la lógica de priorización y el comportamiento esperado se contrastaron con las especificaciones del desafío.

La validación se realizó mediante ejecución local de pruebas, inspección de casos específicos y auditorías de privacidad y evidencias. Esto permitió comprobar el comportamiento de los distintos componentes e identificar limitaciones en escenarios que requieren una interpretación más contextual del texto clínico.

## 7. Estructura del proyecto

```text
estudios-clinicos/
├── data/
│
├── src/
│   ├── __init__.py
│   ├── main.py
│   ├── data_loader.py
│   ├── anonymizer.py
│   ├── extractor.py
│   ├── eligibility.py
│   └── alerts.py
│
├── tests/
│   ├── unit/
│   │   ├── test_age.py
│   │   ├── test_diagnosis.py
│   │   ├── test_eligibility.py
│   │   ├── test_hba1c.py
│   │   ├── test_insulin.py
│   │   ├── test_other_study.py
│   │   ├── test_pregnancy.py
│   │   └── test_vfg.py
│   │
│   ├── integration/
│   │   ├── test_eligibility_pipeline.py
│   │   └── test_full_pipeline.py
│   │
│   └── robustness/
│       ├── test_robustness_insulin.py
│       └── test_robustness_diagnosis.py
│
├── evaluation/
│   ├── audit_privacy_evidence.py
│   ├── evaluate_baseline.py
│   ├── evaluate_classification.py
│   ├── evaluate_extraction.py
│   └── inspect_baseline_errors.py
│
├── analysis/
│   ├── inspect_eligibility.py
│   ├── inspect_insulin.py
│   ├── inspect_insulin_extraction.py
│   ├── inspect_pregnancy_extraction.py
│   ├── inspect_study.py
│   └── inspect_study_extraction.py
│
├── outputs/
├── .gitignore
├── README.md
└── requirements.txt
```

Las carpetas tienen las siguientes responsabilidades:

- `src/`: implementación del sistema.
- `tests/unit/`: pruebas de funciones y componentes individuales.
- `tests/integration/`: pruebas del funcionamiento conjunto de los componentes.
- `tests/robustness/`: pruebas exploratorias con notas ambiguas, abreviadas o con negaciones.
- `evaluation/`: evaluación del desempeño, comparación con baseline y auditorías.
- `analysis/`: scripts exploratorios para inspeccionar notas y resultados.
- `data/`: datos de entrada.
- `outputs/`: archivos generados por el sistema.

## 8. Instalación y ejecución

Se recomienda Python 3.13 o una versión compatible.

### Crear entorno virtual

```bash
python -m venv .venv
```

Activar en Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Instalar dependencias:

```bash
pip install -r requirements.txt
```

### Ejecutar el sistema

Desde la raíz del proyecto:

```bash
python src/main.py
```

Los avisos generados se guardan en:

```text
outputs/avisos_medicos.csv
```

### Ejecutar pruebas

Pruebas unitarias:

```bash
python -m pytest tests/unit -v
```

Pruebas de integración:

```bash
python -m pytest tests/integration -v
```

Pruebas funcionales (unitarias y de integración):

```bash
python -m pytest tests/unit tests/integration -v
```

Pruebas exploratorias de robustez:

```bash
python -m pytest tests/robustness -v
```

**Nota:** las pruebas de robustez buscan identificar limitaciones de la implementación actual. Por ello, algunos casos pueden fallar intencionalmente al contrastar el comportamiento observado con el comportamiento deseable. Sus resultados deben interpretarse como hallazgos exploratorios y no como fallos de la suite funcional.

### Ejecutar evaluaciones y auditorías

Evaluación del clasificador principal:

```bash
python -m evaluation.evaluate_classification
```

Evaluación del baseline:

```bash
python -m evaluation.evaluate_baseline
```

Auditoría de privacidad y evidencias:

```bash
python -m evaluation.audit_privacy_evidence
```

Evaluación de extracción:

```bash
python -m evaluation.evaluate_extraction
```

## 9. Evaluación del desempeño

La evaluación de clasificación se realizó utilizando las 30 notas que cuentan con etiquetas de referencia. El sistema procesa las 60 notas disponibles, pero las restantes no se utilizaron para calcular métricas de clasificación.

**Justificación de las métricas**

Se utilizó Macro-F1 como métrica principal de comparación, ya que el problema contempla tres clases de salida y existe una distribución desigual de notas entre ellas. Esta métrica calcula el F1 de cada clase y promedia sus resultados otorgándoles el mismo peso, evitando que el desempeño en las clases más frecuentes oculte un rendimiento deficiente en las menos representadas.

Adicionalmente, se reportó la exactitud como medida del rendimiento global, junto con precisión, recall y F1 por clase para analizar el comportamiento del sistema en cada categoría. También se consideraron los falsos descartes de candidatos, dado que identificar incorrectamente a un posible candidato como no elegible es un error especialmente relevante en el contexto del desafío.

### Distribución de etiquetas

| Resultado | Cantidad |
|---|---:|
| `posible_candidato` | 10 |
| `no_candidato` | 14 |
| `revisar` | 6 |
| **Total** | **30** |

### Resultados del asistente

| Métrica | Resultado |
|---|---:|
| Exactitud | 1,000 |
| Macro-F1 | 1,000 |
| Precision por clase | 1,000 |
| Recall por clase | 1,000 |
| F1 por clase | 1,000 |
| Falsos descartes de candidatos | 0 |

El sistema clasificó correctamente las 30 notas etiquetadas y no descartó incorrectamente a ninguno de los 10 candidatos de referencia.

### Comparación con baseline

Se implementó un baseline basado en palabras clave y expresiones regulares simples, sin interpretación contextual completa de negaciones ni tratamiento adecuado de información faltante.

| Métrica | Baseline | Asistente |
|---|---:|---:|
| Exactitud | 0,533 | 1,000 |
| Macro-F1 | 0,394 | 1,000 |

El baseline presentó dificultades principalmente al interpretar negaciones y distinguir entre ausencia de información y evidencia explícita.

### Análisis de errores del baseline

**NOTA-003 — Interpretación de negaciones**

La nota contiene «Sin insulina». El baseline detecta la palabra `insulina` y clasifica al paciente como no candidato, sin interpretar que su uso está explícitamente negado.

**NOTA-015 — Negaciones e información faltante**

La nota indica «No usa insulina», pero no contiene información sobre participación en otros estudios clínicos. El baseline no interpreta correctamente la negación ni representa adecuadamente la información faltante. El resultado esperado es `revisar`.

**NOTA-019 — Ausencia de información**

La nota no menciona el uso de insulina. El baseline no distingue adecuadamente entre ausencia de información y evidencia negativa, por lo que puede clasificar incorrectamente al paciente como posible candidato. El resultado correcto es `revisar`.

### Análisis de errores por criterio

El análisis de errores por criterio permite identificar qué reglas de inclusión o exclusión podrían explicar una clasificación incorrecta. Sin embargo, en la evaluación del asistente no se registraron clasificaciones incorrectas entre las 30 notas etiquetadas. Por lo tanto, no existen errores de clasificación que puedan desglosarse por criterio en este conjunto.

La evaluación individual de los criterios se complementó mediante pruebas unitarias de edad, diagnóstico, HbA1c, función renal, uso de insulina, embarazo y participación en otros estudios clínicos. Estas pruebas permiten verificar el comportamiento de cada regla, incluyendo límites, negaciones e información faltante.

## 10. Evaluación de robustez: notas ambiguas, abreviadas o con negaciones

Se realizaron pruebas exploratorias adicionales para evaluar el comportamiento de los extractores ante formulaciones diferentes de las utilizadas en los casos funcionales habituales.

El objetivo fue identificar limitaciones en el reconocimiento de abreviaciones, la interpretación de negaciones y la distinción entre antecedentes históricos, sospechas y condiciones actuales. Estas pruebas no buscan demostrar que todas las variaciones estén soportadas, sino identificar escenarios que requieren un tratamiento más robusto.

### Uso de insulina

Se evaluaron cinco escenarios:

| Caso | Comportamiento observado | Resultado |
|---|---|---|
| «No utiliza insulina actualmente». | Reconoce la negación y devuelve `False`. | Aprobado |
| «Se suspendió el tratamiento con insulina». | Interpreta la mención como uso actual. | Fallido |
| «Antecedente de uso de insulina». | Interpreta la mención como uso actual. | Fallido |
| «Usaba insulina anteriormente». | Interpreta la mención como uso actual. | Fallido |
| «No se descarta el uso de insulina». | Interpreta la mención como uso actual. | Fallido |

**Resultado: 1 de 5 pruebas aprobadas y 4 limitaciones identificadas.**

### Diagnóstico de diabetes

Se evaluaron siete escenarios:

| Caso | Comportamiento observado | Resultado |
|---|---|---|
| «DM2». | No reconoce la abreviación. | Fallido |
| «DMT2». | No reconoce la abreviación. | Fallido |
| «DM tipo 2». | No reconoce la abreviación. | Fallido |
| «Niega tener diabetes mellitus tipo 2». | Extrae el diagnóstico pese a la negación. | Fallido |
| «Madre con diabetes mellitus tipo 2». | Extrae el diagnóstico sin distinguir el antecedente familiar. | Fallido |
| «Se sospecha diabetes mellitus tipo 2». | Extrae el diagnóstico sin distinguir la sospecha. | Fallido |
| «Diabetes mellitus tipo 2 diagnosticada el 15/04/2019». | Reconoce el diagnóstico, pero no extrae la fecha. | Fallido |

**Resultado: 0 de 7 pruebas aprobadas y 7 limitaciones identificadas.**

### Resultados generales de robustez

| Extractor | Pruebas exploratorias | Aprobadas | Limitaciones identificadas |
|---|---:|---:|---:|
| Insulina | 5 | 1 | 4 |
| Diagnóstico | 7 | 0 | 7 |
| **Total** | **12** | **1** | **11** |

Los resultados muestran que los extractores dependen de patrones léxicos específicos y presentan dificultades para interpretar información contextual. Entre las principales limitaciones se encuentran la temporalidad del uso de insulina, las negaciones ambiguas, las abreviaciones clínicas, los antecedentes familiares y las sospechas diagnósticas.

Estas limitaciones se documentan como oportunidades de mejora. No se incorporaron correcciones a los extractores durante esta evaluación exploratoria.

## 11. Privacidad y trazabilidad

Se realizó una auditoría sobre las 60 notas:

- 10 notas originales contenían información personal detectable mediante los patrones implementados.
- No se detectaron coincidencias de esos patrones después de la anonimización.
- Se examinaron 367 evidencias extraídas.
- Las 367 evidencias correspondieron a fragmentos literales de sus respectivas notas.
- No se detectó información personal en las evidencias examinadas.

Los avisos utilizan códigos con formato `PAC-###`, tienen un máximo de 60 palabras y no incluyen los identificadores personales originales.

La auditoría depende de los patrones definidos y no garantiza la detección de todos los formatos posibles de información personal.

## 12. Limitaciones

- El sistema utiliza reglas y expresiones regulares, por lo que depende de los formatos y expresiones contemplados.
- La extracción puede no reconocer formulaciones clínicas diferentes a las definidas.
- La interpretación de negaciones y contextos clínicos complejos puede requerir revisión adicional.
- El extractor de insulina no distingue adecuadamente entre uso actual, antecedentes históricos y algunas negaciones ambiguas.
- El extractor de diagnóstico no reconoce algunas abreviaciones clínicas y no distingue adecuadamente entre diagnósticos confirmados, negaciones, antecedentes familiares y sospechas.
- La extracción de fechas depende de los formatos contemplados en los patrones implementados.
- La anonimización no garantiza la detección de toda información personal identificable.
- La evaluación de clasificación se realizó sobre un conjunto pequeño de 30 notas etiquetadas.
- El resultado perfecto obtenido en ese conjunto no demuestra capacidad de generalización a notas clínicas reales.
- La evaluación automatizada requiere validación por profesionales de salud antes de cualquier decisión clínica.

## 13. Costos

El procesamiento se realiza localmente mediante Python, sin utilizar servicios externos de inferencia pagados.

El costo por nota asociado a servicios externos de inferencia es $0. Esto no considera costos de infraestructura, desarrollo ni operación.

## 14. Consideraciones finales

Este proyecto es un prototipo de apoyo a la evaluación de elegibilidad para estudios clínicos. Combina anonimización, extracción de información, reglas de decisión y generación de evidencias para facilitar la revisión médica.

La separación modular permite mantener la trazabilidad de los resultados y validar de manera independiente los componentes del sistema. Los resultados obtenidos muestran un buen desempeño sobre las notas etiquetadas disponibles, aunque deben interpretarse considerando el tamaño y las características del conjunto de evaluación.

La evaluación exploratoria permitió identificar limitaciones específicas en la interpretación del lenguaje clínico, complementando las métricas de clasificación y las pruebas funcionales con una revisión de escenarios ambiguos, abreviados y negados.