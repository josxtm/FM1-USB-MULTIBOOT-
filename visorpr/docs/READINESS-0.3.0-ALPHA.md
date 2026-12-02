# Puerta de integración v0.3.0-alpha — F4/F5/F6
Revisión 2026-12-02, base 6cb14e63. CI 46860970947 sigue in_progress; no se lanza un nuevo build hasta cierre. No constituye aceptación de release.

| Criterio | Evidencia actual | Pendiente |
|---|---|---|
| A01 | Agenda v24 recuperada; GUI nativa | Comparación visual física y aprobación |
| A02–A03 | CI 46857964250, emulador release, rotación, reinicio y arrastre | Repetir tras aislamiento; dispositivos reales |
| A04–A05 | Lector y fixtures con SHA, permisos de solo lectura y selector | App A y repos autorizados reales |
| A06 | 16 nodos, 23 aristas declaradas, 13 eventos; continuidad entre dos revisiones, fuentes con SHA, diálogo Fuentes en emulador | Consulta pública real en Android, alcance universal de relaciones más allá de una PR, selección de paquete en UI, cobertura parcial explícita |
| A07–A08 | Prueba de teclado/rotación y borrador persistente; dictado implementado | Micrófono y permisos en dispositivos reales; minimizar/restaurar |
| A09 | Captura capa propia, límites y pruebas unitarias | Comprobación de captura/preview/retirada y persistencia de adjuntos en emulador y tablet |
| A10–A11 | Transporte simulado, consentimiento, manifiesto, aislamiento y recuperación | App B privada, envío/lectura real autorizado, no duplicación; mantener bloqueado feedback de repo privado observado |
| A12 | Release 46857964250: lanzamiento 1278 ms, 134/135 muestras exceden 16.67 ms; arrastre funcional 4/4 | Nuevo ensayo 46860970947; tiempos de interacción, caché y offline; grafo grande; prueba física |
| A13 | Candidato v0.2.0 sin firmar, firma efímera QA; procedimiento propietario | v0.3.0, firma persistente y actualización sin pérdida |
| A14 | Trabajo limitado al módulo y workflow exclusivo | Auditoría final de diff |

## Preparación del siguiente ensayo independiente
En qa/device_performance.py, después de los cuatro arrastres y del diálogo Fuentes (fuera de intervalos de medición):
- Abrir menú de paquetes, seleccionar un ID histórico conocido, comprobar arista observada y detalle; limpiar selección y verificar los 16 nodos y posiciones originales. No atribuir tráfico a la selección.
- Abrir Feedback desde el grafo histórico, usar exclusivamente la nota sintética local, verificar adjuntos iniciales, pulsar 📷 Captura, esperar vista previa y un adjunto PNG, cerrar/reabrir y comprobar persistencia, quitar ese adjunto y verificar eliminación. No usar red, cámara física o datos privados. Verificar por captura del PNG real que no contiene overlay (revisión visual o prueba de píxeles específica); no confundir la vista previa con prueba de exclusión. No mezclar esta operación con intervalos de framestats.
- Medir panel abierto/cerrado con trayectorias libres y sin tapar objetivo. Si no hay área segura, registrar escenario no ejecutado y no certificarlo. Guardar rectángulos y trazas; no relajar puertas existentes.
- Mantener fixture de topología fija. Grafo sintético 10/25/50/100 requiere infraestructura de prueba separada y claramente etiquetada, no incorporar datos ficticios a modo real.

## Contrato de versión: cambios obligatorios al promover el hito
Actualmente versionName=0.2.0-alpha y versionCode=3 en visorpr/app/build.gradle.kts. tools/alpha_package.py tiene VERSION/CODE y nombres derivados; qa/test_validation.py importa constantes. Workflow usa nombres literales en adb install y artefacto publicado. README contiene el comando y huellas históricas de 0.2.0. No reemplazar evidencias históricas. Al promover, actualizar las cuatro superficies conjuntamente (preferible fuente única de identidad de hito con validación cruzada), conservar compatibilidad del firmador anterior vía commit original; v0.3.0-alpha/code 4 propuestos, no aplicados. Verificar coincidencia de manifiesto, APK, commit, run, nombre de artefacto, certificado y SHA; no publicar firma efímera ni crear clave propietaria en CI. Un candidato sin firmar no es una APK instalable. Si hay instalación previa, no desinstalar para corregir conflicto de firma.

## Decisión actual
No promover el hito hasta cerrar el ensayo activo y revisar regresiones. No cambiar Agenda, otros módulos, permisos ni automatizaciones. No hay acceso a feedback privado autorizado ni dispositivo físico en este ciclo. La matriz registra límites; no asigna porcentajes inventados.


## F4/F5/F6 — hito 0.3.0-alpha solicitado
CI [46862737330](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46862737330) SUCCESS, job 143395978621. Gradle 2m52s, release 1m43s. 227 Android, 20 Python, 0 errores/omisiones, 25 Warning/2 Hint. Emulador: 4 arrastres correctos, panel Fuentes, selección de paquete histórico, captura/preview/recuperación tras reinicio/retirada UI correctas. Exclusión de píxeles del overlay no verificada. Lanzamiento 1532 ms, 114/114 muestras sobre 16.67 ms; P50 86.221/66.796/55.237/83.525 ms. Evidencia 15594941844. Se promueve identidad de hito 0.3.0-alpha/code 4, alineación Gradle/packager/workflow y prueba cruzada adicional (21 Python previstos). Se solicita [alpha-candidate], artefacto sin firmar solo tras CI correcto. No es aprobación de F4/F5/F6 ni release distribuible. Firma persistente, App A/B, pruebas físicas, captura píxeles, carga de grafos grandes y fluidez pendientes. Sin modificación de otros módulos.