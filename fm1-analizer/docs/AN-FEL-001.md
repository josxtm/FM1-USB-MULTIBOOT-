# AN-FEL-001 — Felucca LCD / LIVE
Fecha: 2026-12-11. Investigación documental, no implementación ni prueba física propia.
Recepción SCREEN: [3b622a2](https://github.com/josxtm/FM1-USB-MULTIBOOT-/commit/3b622a20635ec5f37834ca52c98503142726dd29). SCREEN informa USB MIDI recibido, LCD negro y solicitudes Big Screen sin respuesta.
## Evidencia contrastada
Repositorio hugelton/Felucca, tag v1.8.4:
- firmware/src/editor.c blob 5584a0cd181f7cc49c4f0f40187bfc9c3b19d292 y web/EDITOR_PROTOCOL.md blob 476144ac10b8ab0a71b313806f710a9ff0fca987 coinciden con SCREEN. WATCH caduca tras 3 s sin solicitudes; cualquier solicitud válida renueva.
- firmware/src/lcd.c blob 47fcb191ed697ffd5747366c432797d3900befdd: ST7789 240x240 SPI1 DMA, lcd_fill/blit/data. v1.4.1 y v1.6.1 comparten blob 46beb7b56000a0995dbf04e2161b0eb9989c5959. No salida LCD USB localizada en estos archivos ni en la inspección de console.c.
- web/emu/felucca_web.c blob 847e2c93f77adde872241c8f6db69561674a2958: framebuffer RGB565 115200 bytes, orden de bytes del panel; web_screen y web_screen_draws. web_midi solo admite mensajes de canal 0x80..0xEF; no FL SysEx. web_test_cursor y LEDs son estados virtuales, no telemetría física.
- web/emu/worklet.js blob 204cb85ebad1108798bf4660f7fb675cb643edd9: copia framebuffer desde memoria WASM cuando cambia contador.
- firmware/src/editor_menu.c blob 8b083008451eee8e5719a5a3cfe1aa14b2c970b9: MENU_DESC 72 describe valores, nombres, pestañas y límites; ajustes de color, estilo, animación, HOME, etc. No prueba de página/cursor activo. MENU_SET modifica estado y queda excluido.
## Dictamen provisional
A: mirroring nativo USB no localizado, no descartado exhaustivamente. B: renderer original WASM reutilizable en principio, sincronización parcial candidata; requiere adaptador offline de estado, no inyección de eventos inventados. C: modificación firmware fuera de alcance. LIVE no equivale a LCD físico.
## Plan
F03 identidad; F06 parser FL offline; F08 comparación RGB565/orden bytes; F10 fixtures y replay; F12 estado conocido/desconocido y obsolescencia; F13 perfil declarativo; F14 entrega SCREEN. Verificar licencias GPL-3.0-only y dependencias antes de incorporar código. No TX, no QueryGate, no hardware, no modificación SCREEN.
Pendientes: tags históricos (endpoint rechazado), forks, BSP, CAST Skiff, ejecución WASM, cobertura de estados físicos. No certificación ni permiso TX.
