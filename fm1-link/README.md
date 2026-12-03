# FM1 LINK !!
Unreleased — primera revisión de desarrollo, 2026-12-03 UTC.

Router MIDI autónomo para Raspberry Pi Zero W original (ARMv6, 512 MB), dos M-VAVE FM-1 y Arturia MiniLab 3. No modifica firmware, bootloader ni hardware. Audio independiente del MIDI.

## Requisitos e inicio rápido (prototipo)
Raspberry Pi OS Lite 32 bits compatible ARMv6; hub USB alimentado sin retroalimentación, adaptador OTG y tres cables de datos. Conectar alimentación de la Pi por PWR IN. Arrancar los FM-1 en firmware musical, no en DOWNLOAD MODE.
Instalar desde una conexión temporal: `sudo apt install alsa-utils python3`.
Desde este directorio:
```sh
python3 router.py list
python3 router.py check routes.example.json
python3 router.py apply routes.json
python3 -m unittest discover -s tests -v
```
Copiar routes.example.json a routes.json y sustituir todos los endpoints por los observados en aconnect. Comprobar manualmente los puertos de entrada/salida y que no exista ningún retorno MIDI. Los identificadores ALSA son temporales; no reutilizar tras desconexión. apply verifica capacidades y añade rutas explícitas; no elimina rutas existentes. No ejecutar como root salvo necesidad justificada. No se instala servicio automático todavía.
## Arquitectura
MiniLab -> ALSA -> FM-1 A/B; opcionalmente reloj A -> B (solo con firmware y filtro comprobados). No habilitar esa ruta sin filtrar si también transporta notas. La primera revisión solo configura rutas completas; filtrado, identificación persistente, motor de reloj C/ALSA y web serán etapas separadas. Un único reloj maestro; prohibidos bucles. Sin audio USB ni flasheo.
## Guion y aceptación
1. Prototipo de inventario y rutas explícitas, pruebas de fixtures.
2. Identidad por topología USB/serial, hotplug y reconciliación; no asumir que dos FM-1 iguales tienen serial distinto.
3. Filtrado por clase/canal, clock 24 PPQN y transporte; reloj planificado, medición de jitter.
4. Web local autenticada, perfiles, AP Wi-Fi, persistencia y arranque.
5. Mapas por firmware y MiniLab; firmware y versión en cada ensayo.
6. Imagen SD reproducible y prueba física de 8 h; cero pérdidas en corpus definido, latencia P95 <3 ms, jitter P95 <1 ms, CPU <30%, RAM <200 MB (objetivos, no mediciones).
## Referencias de investigación pendientes de auditoría de código/licencias
- https://github.com/wamdam/raspimidihub — referencia web y gestión de dispositivos, no certificada para ARMv6.
- https://github.com/roge-rm/otto — host portátil.
- https://github.com/matemaciek/miropi — referencia Pi Zero.
- https://www.alsa-project.org/alsa-doc/alsa-lib/seq.html — API ALSA.
No se incorpora código de terceros en esta revisión; verificar SHA, licencia y dependencias antes de reutilizar.
## Cambios / historial
2026-12-03: rama inicial; inventario y validación de rutas unidireccionales explícitas. CI #1: PASS, 8/8 pruebas unitarias con fixtures/mocks, validación de JSON y compileall. Checkout b42f134f09d4bc2c26e010544b4f446920c33785; [run 47206987568](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/47206987568), job 144613774057; 2026-12-03 21:28 UTC. ARMv6 y hardware físico: SKIPPED (sin acceso). [PR de inventario #120](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/120) abierta, no integrada. No hay release, imagen SD ni validación física.
## Incidencias conocidas
- Identidad ALSA cambia al reconectar: no hay persistencia ni hotplug.
- Las conexiones externas pueden formar bucles: aplicar solo con topología controlada, revisar aconnect -l; el prototipo comprueba ciclos en el conjunto solicitado, no en conexiones externas.
- Si falla una conexión, pueden quedar las anteriores activas; inspeccionar aconnect -l y desconectar manualmente con aconnect -d origen destino.
- Compatibilidad Clock/CC/USB y temporización de cada firmware: no acreditadas físicamente.
- El prototipo no filtra eventos ni asegura ejecución en tiempo real.
## Mantenimiento y seguridad
Aplicar [FM1 DOCUMENTATION STANDARD v1.0](../FM1-DOCUMENTATION-STANDARD.md), AGENTS.md y CONTRACT v2. No publicar secretos, imágenes privadas ni pruebas ficticias. Mantener historial, referencias, pruebas PASS/FAIL/SKIPPED y compartir únicamente hallazgos nuevos validados mediante PR documental. Sin AUTO-RESOLVED ni automatización nueva autorizada. Mantener rama de producto fuera de main; registro central por PR documental separada.
