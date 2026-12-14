# SYNOPTIK Studio · prototipo F05 v0.1

**DOTJAV · SYNOPTIK-DOTJAV-F05-DESIGN-01 · 2026-12-12 UTC**  
Base de diseño: `6cd2c69320d11b3d811178d13891521a0ef3cec4`. Rama propia `design/synoptik-studio-f05` hacia `feat/synoptik-android`. Propuesta para revisión; el diseño no cierra F04/F05 ni acredita 31D.

- [Especificación visual, contrato de interacción y handoff a CODEXJAV](SPEC.md).
- [Prototipo autocontenido](SYNOPTIK-STUDIO-F05-v0.1.html) · [capturas reales del prototipo](capturas.svg) · [pruebas reproducibles](test_studio.py).
- [Coordinación SYNOPTIK SYNC #207](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/207) · [ACK y alcance](https://github.com/josxtm/FM1-USB-MULTIBOOT-/issues/207#issuecomment-7653567431).

## Probarlo sin conexión

Descarga el HTML y ábrelo en el navegador (GitHub muestra su fuente, no lo ejecuta). No pide permisos, no abre dispositivos y no descarga recursos. Para probar persistencia con navegadores que limitan el almacenamiento de `file:`, sirve la carpeta en local: `python -m http.server 8765 --bind 127.0.0.1`, abre `http://127.0.0.1:8765/SYNOPTIK-STUDIO-F05-v0.1.html` y mantén ese mismo origen al recargar.

1. Abre **Cuatro esquinas** sin escanear, mueve los tiradores 1–4 o usa las flechas, y confirma. Si cruzas esquinas, Aplicar se desactiva; Cancelar conserva el recorte anterior.
2. Pulsa **Escanear pantallas**. En la miniatura o la lista añade FM-1 A y una pantalla genérica B; son dibujos sintéticos. Arrastra por el nombre y cambia el tamaño con ◩. Las flechas ofrecen una alternativa sin arrastre.
3. **Guardar distribución**, recargar, elegirla y **Restaurar**. Recupera cajas y esquinas, no sesiones ni píxeles. En cada panel, Ajustar → Aplicar confirma nuevamente el encuadre simulado.
4. Abre **Simular incidencias → A · Ocultar LCD en 5 s** y pulsa **Modo LIVE**. A queda vacío sin ocultar B. El candado exige confirmar para volver a edición. Si el navegador no concede pantalla completa, la interfaz sigue bloqueada.
5. Para ensayar otros avisos, en edición usa caducidad, calidad baja, identidad dudosa y desconexión. Tras reconectar hay que confirmar cada encuadre. Nunca se muestra una imagen sintética como captura actual.

La vista de muestra no es el resultado de rectificar el quad: edita y valida las esquinas de una referencia dibujada, guarda la geometría y muestra paneles gráficos independientes. Para rectificar píxeles CODEXJAV integrará la referencia de #212 con el adaptador de #210; no hay una segunda implementación de visión. El selector de aspecto y las cajas no estiran los dibujos de referencia. La demo simula estados, no mide la caducidad de fotogramas reales ni valida el umbral de 500 ms. No implementa orden manual de capas, importación/exportación, diálogo de permisos ni mediciones de calidad real. Estos son puntos de handoff, no fallos de Android verificados.

## Resultados de prueba

**PASS 10/10** en Linux, Python Playwright 1.62.0, Chromium 158.0.8127.0. Ventanas 1280×800 y 1024×600, toque simulado mediante Chromium y teclado. Servidor local. Cero solicitudes externas y cero errores JS registrados en ese recorrido. No se midió una tablet física ni lector de pantalla. CI/APK, USB y visión real: **NO EJECUTADO**. Las capturas son de esa ejecución en navegador, no de Android.

```sh
# En un entorno Python con Playwright 1.62.0 y Chromium disponible:
python -m pip install playwright==1.62.0
python -m playwright install chromium
python test_studio.py
# Con un Chromium ya instalado, se puede indicar CHROMIUM=/ruta/al/binario.
# EVIDENCE_DIR opcional: carpeta existente para guardar ambas capturas PNG.
```

| Verificación ejecutada | Resultado |
|---|---|
| Alta manual sin escanear y retirada | PASS |
| Escáner simulado, selección en contorno y lista, dos paneles y antidupe | PASS |
| Rechazo de geometría cruzada, cancelar, mover un tirador y comprobar tamaño | PASS |
| Arrastre táctil y redimensionamiento individual, A permanece igual | PASS |
| Guardar, no sobrescribir, recargar y restaurar sin confirmar píxeles | PASS |
| Caducidad, degradación, ambigüedad y recuperación separada | PASS |
| Una sesión nueva no restaura píxeles sin confirmación por panel | PASS |
| Bloqueo LIVE, pérdida visible, cancelación y salida deliberada | PASS |
| Carga inválida no destruye; ni errores JS ni peticiones externas | PASS |
| Viewport horizontal 1024×600 sin desplazamiento horizontal | PASS |

Incidencia del banco de pruebas: la descarga de Chromium mediante CDN de Playwright devolvió HTTP 403. Se ejecutó la misma suite con Chromium 158 de una distribución separada; no se añadió dependencia al prototipo ni al proyecto Android.

## Huellas SHA-256

| Archivo | Bytes | SHA-256 |
|---|---:|---|
| SPEC.md | 17950 | `9da15c280d7ed4fb91f8c6960a233b7645b72417cdd4922598a304dd12851614` |
| SYNOPTIK-STUDIO-F05-v0.1.html | 28519 | `b012b49eaa79fc3467fec09bda3373b44b1cbf7e9bb1464b58d86dd2366e9048` |
| test_studio.py | 8366 | `85de2e1910fd1780cc2e4cb9138013db1f1424f073948e087630d3cc65445993` |
| capturas.svg | 79461 | `c1a4ee3d775683df59fe63406d0003aa3100a1462732df3b67bce214baf68a00` |

## Siguiente acción y límites

CODEXJAV: revisar primero el flujo manual y el límite de render de #210/#212 (sesión, frescura e identidad); acordar interfaz antes de conectar autoescaneo. CODEXJOS: detector y asociación no se modifican. DOTJOS: revisión independiente y confirmación de destinos de custodia. No se añade APK, ni se modifica Android/Gradle, arquitectura, icono oficial, otros módulos ni workflows; no se solicita merge. Sin material privado, TX MIDI, audio ni acceso a instrumentos.

Normas: [FM1 DOCUMENTATION STANDARD](../../../FM1-DOCUMENTATION-STANDARD.md) y [FM1 CENTRAL ARCHIVE](../../../FM1-CENTRAL-ARCHIVE.md). Estado de custodia del lote al publicar: **NOT_VALIDATED**; desde DOTJAV no se localizó el destino canónico ni una carpeta de réplica autorizada para SYNOPTIK. Se solicita confirmación al responsable de archivo por SYNC, sin publicar rutas privadas. La PR es evidencia pública de diseño, no duplicado de respaldo acreditado.
