# Metodología de contraste y análisis

## Entradas, proceso y resultados

~~~mermaid
flowchart LR
  R[Radar: fuentes y hallazgos] --> K[Knowledge: contraste]
  B[Base central e índices] --> K
  K --> C[Identidad y evidencia]
  C --> T[Ficha / clasificación / práctica]
  T --> L[Lote conforme al contrato]
  L --> A[Auditoría CHOA]
  A --> P[Índice de destino]
  C -. Laguna real .-> R
~~~

El diagrama declara responsabilidades; no representa telemetría ni un proceso automáticamente ejecutado.

1. Recuperar la revisión de la base, los lotes previos, el índice correspondiente y auditoría disponible. Evitar rehacer un contraste cerrado.
2. Identificar proyecto, fork/variante, tag, versión y autor. Separar versión declarada, publicada, experimental e instalada. Ante discrepancia, guardar alternativas con referencias, sin decidir por número mayor.
3. Contrastar la afirmación con fuente primaria y, si procede, código fijado por commit. Si solo existe una fuente secundaria, indicar alcance. Cuando falte evidencia, pedir a Radar una búsqueda concreta mediante el procedimiento compartido, no simular un mensaje.
4. Redactar características y limitaciones, justificar clasificación y prácticas con funciones realmente documentadas. Distinguir resultados esperados de resultados observados.
5. Conservar evidencia y estado por destino según [CONTRACT v2](../CONTRACT.md). Publicar una aportación nueva mediante PR trazable, sin modificar lotes históricos.
6. Comprobar identidades y conflictos. La precedencia automática original > research > seed mantiene índices construibles, no prueba que la variante seleccionada sea verdadera. Revisar alternativas; CHOA audita y CHOCOR coordina dependencias reales.
7. Registrar resultado, evidencia, límites y próxima prioridad en el informe ordinario. Si no cambia nada, justificar no-op sin otro commit.

## Niveles y límites de evidencia

- Fuente localizada: no equivale a lectura o contraste.
- Documentación y código: describen comportamiento de una revisión; no demuestran prueba física.
- Prueba software/emulada: especificar entorno, fixture y revisión; no extrapolar al dispositivo.
- Física externa/propia: utilizar los campos exigidos por CONTRACT v2 y distinguir autor, hardware, firmware y resultado.
- Estado de integración: pending, prepared, integrated o blocked según evidencia por destino. Recepción de un índice no implica uso en una aplicación.

## Validación reproducible
Desde raíz del repositorio, para validar infraestructura en una copia de revisión fijada (no requiere búsqueda externa):
~~~sh
python3 -m unittest discover -s fm1-practice/knowledge-base -v
python3 fm1-practice/knowledge-base/build.py --out /tmp/fm1-kb-check --version doc-check
~~~
Consultar índices, conflictos y auditoría del workflow existente. Estos comandos no prueban comportamiento musical ni certifican nuevas fichas por sí solos. No ejecutar compilaciones, cargas o cambios de firmware para cerrar documentación.

[Clasificación](CLASSIFICATION.md) · [Historial](HISTORY.md) · [Responsabilidades](../MODULE-RESPONSIBILITIES.md).
