# Operación, arquitectura y verificación

## Flujo de trabajo

~~~mermaid
flowchart LR
  S[Fuentes] --> R[Radar: localiza y registra]
  C[Base central e inventario] --> R
  R --> K[Knowledge: contrasta y clasifica]
  R --> B[Lotes trazables]
  K --> B
  B --> C
~~~

El flujo representa responsabilidades, no tráfico observado ni un envío automático. Knowledge Radar comparte una sola tarea; no simular mensajes entre funciones.

1. Leer [base central](../README.md), [contrato](../CONTRACT.md), lotes existentes e índices/auditoría del SHA pertinente; verificar si la misma fuente, variante y versión ya están documentadas.
2. Consultar el [directorio permanente de fuentes](SOURCE-REGISTRY.md) y aplicar sus prioridades y límites en el ciclo existente; recuperar checkpoints de consulta y deduplicar por identidad canónica. Priorizar una laguna de PRACTICE, una solicitud real o una novedad no duplicada. Consultar fuentes primarias y utilizar fuentes comunitarias con atribución y limitación.
3. Registrar URL, autor, fecha de consulta, versión/tag/commit si consta, afirmación, tipo de fuente y verificación. Si solo se localiza el recurso, no afirmar lectura. Distinguir pre-release y release ordinaria.
4. Si hay bloqueo de acceso, registrar la búsqueda real y motivo en [investigaciones](../catalogue/INVESTIGATIONS.md) cuando corresponda a su esquema. Probar una alternativa permitida, no repetir consultas indefinidamente ni concluir ausencia de manual por HTTP 403/429.
5. Aportar novedad en lote conforme a CONTRACT v2, con destinos y evidencia explícitos; conservar lotes previos. Knowledge contrasta la afirmación y justifica clasificación; ANALIZER conserva autoridad de compatibilidad. Si no existe novedad, no-op justificado.
6. Verificar diff, links y CI aplicable; registrar en informe ordinario, sin inventar prueba física ni entrega privada.

## Herramientas auxiliares
Desde la raíz, para validación local de metadatos/packaging sin refresco de fuentes:
~~~sh
cd fm1-practice/knowledge-base
python3 -m unittest test_catalogue.py test_pipeline.py
python3 package_radar.py --out /tmp/fm1-radar --version 1.4-test
python3 -m zipfile -t /tmp/fm1-radar/FM1-FIRMWARE-RADAR-v1.4-test.zip
~~~

`discover_docs.py` localiza candidatos en árboles de repositorios. No equivale a leer manuales. Soporta límite y reanudación; registra errores HTTP y detiene recorrido ante 403/429. Ejecutar solo cuando haya una búsqueda autorizada y revisar duplicados previamente; no es necesario para mantenimiento de Markdown.

El refresco compartido se solicita por `catalogue/request.json` una vez por día UTC y lo ejecuta el workflow existente al fusionar. Consultar [procedimiento](../catalogue/README.md) antes de solicitar; una validación de PR no implica consulta externa. `package_radar.py` usa instantánea local y puede producir un ZIP auxiliar, no un ZIP maestro de PRACTICE. No generar entregas por documentar.

## Criterios de aceptación
- Identidad/variante inequívoca; fuente pertinente, evidencia y fecha.
- Ausencia de duplicación respecto al lote anterior y destinos explícitos.
- Estado de verificación compatible con el contrato; distinguir documento, código, emulación y prueba física.
- Errores sanitizados y límites conservados; no incluir credenciales, originales protegidos ni archivos de firmware.
- Referencias comprobables y resultado real de CI, incluyendo omisiones.

[Historial](HISTORY.md) · [Incidencias](KNOWN_ISSUES.md) · [Mantenimiento](../DOCUMENTATION-MAINTENANCE.md).
