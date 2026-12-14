# EMU-CJ-002 — revisión de Dirección, 2026-12-14

## Dictamen

ACCEPTED_AGENT_EVIDENCE para USB IN PCM24 de V15 y paridad PCM16 de Felucca 1.8.4 en el escenario fijado, no aprobación de producto ni sustitución del motor original. Fuente: [PR #227](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/227), head a6fe2754533471ecc95afaf357eb27645cbbb367, código ensayado 4db1f2975894a23d0713d6ca6119122cd7b64345, recibo blob 90bf8ff65d2df58a20ac2b9a620598ff89e08fa0. Se revisaron README, acceptance.json, acceptance.log, build.log y diff de compilación, parche y verificador. No se repitió la ejecución ni se leyó el binario localmente en Dirección.

- Candidato SHA-256 2abda55046f1eccc5d514b6123e9f5aed99fad9425213a96e98e6525dcf7e283, 5698464 bytes según informe. Motor oficial dcd6016abb2c8166e919ff9b4742543f04b1df916c568b5fe80afdf1774302b6 queda intacto y es el fallback manual de referencia, nunca sustitución automática para ensayos PCM24.
- Compilación reportada Rust/Cargo 1.100.0 offline --locked; error inicial E0658 conservado. USB Rust 5/5, Python 29/29 normal y optimizado. El parche detiene la traza en el límite del guardado, no recorta muestras; verificador contrasta los contadores. Dos rondas aceptadas después de un ensayo inicial fallido por 40 paquetes de cola.
- Se comprobaron programáticamente las igualdades de tamaño/tramas/ancho/canales del recibo, igualdad de los tres hashes PCM16, consistencia de muestras y control silencioso, y condiciones de red declaradas. PCM16 429936 bytes, SHA db4abb81b2129ffef36b0391e3aa0a48132d3f411d25d1ccfd9b181db3eafa8d; PCM24 492948 bytes, SHA cd33b4ff4e585a172bd74d4793e24fcd22423a200d64c6b23cc7f44e8f073627; control sin notas RMS cero y pico activo 853292. No inferir ENOB, continuidad temporal ni fidelidad física.
- Dropbox: existencia, descargabilidad y tamaño 1998883 bytes del ZIP de entrega confirmados mediante metadatos de lectura posterior; no se releyeron sus bytes ni su CRC en este hilo. El informe de PR declara VALIDATED_SINGLE; registro privado y réplica canónica no verificados por Dirección. No publicar rutas privadas ni URLs temporales.

## Puertas de integración

1. Recuperar ZIP en worker de destino autorizado, verificar su manifiesto, CRC y SHA del candidato; repetir aceptación #227 sin cambiar el binario ni los FWSC.
2. Mantener el candidato en perfil separado, sin alterar LIVE_SHA del controlador original. Integrar parche, verificador y pruebas de #227 tras revisión y autorización de fusión; no confundir perfiles FULL_SYSTEM ni aceptar automáticamente un candidato nuevo.
3. Combinar el aislamiento FS de DOTJOS con el namespace de red en un mismo worker; repetir el ensayo de cuatro instancias y comprobar inaccesibilidad cruzada de RPC. Los ensayos de cada agente no certifican ese aislamiento conjunto.
4. Validar dispatcher con entradas auténticas; recuperar kit DOTJAV o mantener perfiles WASM como NOT_EXECUTED. Segunda copia canónica y aprobación de producto pendientes.

No se fusiona #227 ni #226, ni se cambian permisos, workflows, firmware, hardware o ramas de agentes en esta revisión.
