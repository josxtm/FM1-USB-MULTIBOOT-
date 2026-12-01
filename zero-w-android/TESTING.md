# Compilaciones, pruebas y criterios de aceptación

## Flujos existentes

| Workflow | Alcance de código | Estado de evidencia |
|---|---|---|
| [Zero W - APK](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/d2929877bb5774abf895d5dd2e1e3e15c64c3426/.github/workflows/zero-manager-apk.yml) | Push en android/; checkout upstream fijado, JDK 17, adaptación y assembleManagerDebug; artefacto FM1-Manager-Zero-W. | No se recuperó ejecución/artefacto específico en esta revisión. |
| [Zero W - catálogo](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/d2929877bb5774abf895d5dd2e1e3e15c64c3426/.github/workflows/zero-w-catalog.yml) | Push en zero/; servidor local con fixture, verifica listado y SHA-256 y exclusión de descarga parcial. | Definición inspeccionada, no nueva ejecución. |
| [Zero W - imagen de lectura](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/d2929877bb5774abf895d5dd2e1e3e15c64c3426/.github/workflows/zero-w-image.yml) | Push en image/ o zero/; genera imagen, comprime y adjunta archivo de hash. | No se recuperó imagen ni log de compilación específico; no afirmar build satisfactorio. |

Los workflows son push con filtros de ruta, no CI de Markdown. El conector de consulta por commit devuelve ejecuciones de PR; no permite afirmar ausencia de builds históricos por push. No lanzar compilaciones para documentar.

## Prueba local no física
En copia autorizada del repositorio, desde raíz:
~~~sh
cd zero-w-android/simulation
python3 -m unittest -v test_sector_plan.py
~~~
Los tres métodos de [test_sector_plan.py](simulation/test_sector_plan.py) cubren aplicación vacía/existente, sectores fuera del perfil/respaldo inconsistente y corte con rechazo del plan anterior. Inspeccionados, no ejecutados nuevamente; no acreditar resultado PASS. El modelo no garantiza que el perfil corresponda al mapa real de Flash de un firmware.

## Criterios de aceptación pendientes

| Fase | Evidencia necesaria |
|---|---|
| Imagen | Artefacto exacto, SHA-256 propio, tamaño, particiones y configuración; primer arranque en Zero W original. |
| AP | SSID visible, conexión desde Android, dirección local y ARRANQUE.TXT sin secretos; persistencia tras reinicio. |
| Android | Acceso a FM1DATA, preparación repetida sin borrar archivos, hash coincidente de paquete. |
| Catálogo / USB | Web local sin internet; lista y huellas correctas, diagnóstico USB y modo identificado; ninguna escritura. |
| Futuro programador | Desarrollo autorizado, perfil comprobado, pruebas de protección y recuperación, verificación física explícitamente autorizada. |

No ejecutar la fase física ni generar imagen/APK por esta normalización. Mantener separación entre grabación verificada y arranque musical confirmado. [Guion](GUION.md) · [Historial](HISTORY.md) · [Incidencias](KNOWN_ISSUES.md).
