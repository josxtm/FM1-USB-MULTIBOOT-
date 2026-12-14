# SCREEN-EMU-ACCESS — acceso operativo al emulador central
2026-12-14 · consumidor canónico `screen` · servicio `emulator-qa` · ACK_READ EMU-NOTICE-001.

## Directiva de trabajo
Todo desarrollo de SCREEN que necesite emulación de firmware debe reutilizar el motor HEADLESS central, no crear un motor paralelo. Consultar este documento y la revisión vigente de [EMU-NOTICE-001 (#234)](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/234) y [servicio (#238)](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/238) antes de enviar peticiones. El canal es para agentes/desarrollo, no para el usuario de la APK ni una dependencia de red de Android. No cambiar firmware, hardware, GUI, TX o permisos por esta directiva.

## Acceso acreditado
Operador GitHub `josxtm` (propietario; la identidad del conector debe comprobarse en cada sesión); canal E06, rama `test/fm1-e06-public-request`. La etiqueta screen identifica el consumidor, no una credencial independiente. Se conserva la autorización anterior de otro operador de laboratorio, no se usa como sustituto de la cuenta del propietario. No implica autorización para Google Drive de otra cuenta. El motor y firmware son los originales fijados; no hay otro emulador.

- [SCREEN-EMU-002](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/49234828227): petición propia, CAPTURE_VERIFIED LCD.
- [SCREEN-EMU-003](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/49235893004): petición propia, CAPTURE_VERIFIED y [artefacto LCD](https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/49235893004/artifacts/16727960237) recuperado con CRC y SHA verificados. Retención hasta 2026-12-21T07:31:56Z; no es custodia permanente.
- [Evidencia de consumo y límites](https://github.com/josxtm/FM1-USB-MULTIBOOT-/pull/238#issuecomment-7691100983).

## Cómo realizar una consulta desde cualquier hilo SCREEN
1. Confirmar identidad del conector GitHub (josxtm) y leer el workflow y la sonda de la rama E06; comprobar que no han cambiado de forma incompatible. Última revisión verificada del exportador: `15bda5d756868883119a7655460e3f70727807e8`; workflow `19cc368cc0e1613490d5afd3ce042ba6a979f2c0`.
2. Formular una petición pública no sensible conforme al contrato `fm1.emulator.test/v1`. Hoy: perfil exacto native-felucca-184, FULL_SYSTEM, 100–3000 ms. Para recibir bytes del LCD: solo lcd.ppm y events vacío. Otros eventos/capacidades solo si el contrato y el laboratorio vigente los admiten; no inferir que el exportador los acepta.
3. Canonicalizar JSON en UTF-8 ASCII (claves ordenadas, separadores compactos, sin NaN), calcular SHA-256 de la petición, no del sobre. Ejemplo de construcción local, sin envío:

```python
import hashlib, json
def canonical(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False).encode("ascii")
request = {
    "schema": "fm1.emulator.test/v1",
    "profile": "native-felucca-184",
    "mode": "FULL_SYSTEM",
    "engine_sha256": "dcd6016abb2c8166e919ff9b4742543f04b1df916c568b5fe80afdf1774302b6",
    "subject_sha256": "fdc33af18a8af69a5c4a490afe94e116a5b486608ebb0a17ecb6e539ee3c4ebe",
    "subject_kind": "FWSC",
    "duration_ms": 3000,
    "capabilities": ["lcd.ppm"],
    "events": []
}
pin = hashlib.sha256(canonical(request)).hexdigest()
envelope = {"schema": "fm1.execution.public-request/v1", "consumer": "screen",
            "request_sha256": pin, "request": request}
path = f"fm1-practice/knowledge-base/emulator/headless/public-requests/screen/{pin}.json"
print(path, json.dumps(envelope, indent=2))
```

El ejemplo es exactamente SCREEN-EMU-003 (SHA fe9e0665a6597cd4c01790afd6f8a4f137cc0bb68b772bb0c2a2b990bde07252); no volver a enviarlo como nuevo. Reutilizar su evidencia si sigue accesible. Para una prueba nueva, elegir parámetros justificados y verificar el plan y que el hash no exista antes de crear un único JSON nuevo en E06 con el conector. No editar peticiones antiguas, borrar, force push, cambiar triggers ni reintentar un fallo eludiendo guardas.
4. Guardar SHA del commit de envío. Buscar el run por ese commit y evento push, consultar jobs y log completo. Solo aceptar CAPTURE_VERIFIED con consumidor, perfil, run, commit, SHA de petición y recibo correctos, capacidad solicitada acreditada. Un run pendiente no es PASS.
5. Para LCD, localizar artefacto FM1-E06-PUBLIC-LCD-<run_id>, descargarlo y verificar bytes y SHA del ZIP exterior según metadatos GitHub, ZIP interior según FM1_PUBLIC_LCD_EXPORT, CRC de ambos, lista exacta de miembros (request.json, receipt.json, lcd.ppm, manifest.json), hashes de manifiesto, vínculo del recibo con la petición y hash del LCD en recibo. Verificar P6 240×240 RGB888, cabecera exacta P6\n240 240\n255\n y 172815 bytes en total. No aceptar rutas arbitrarias ni extraer otros miembros. Si faltan archivos/identidad, NOT_EXECUTED o BLOCKED_ACCESS según corresponda.
6. Procesar la imagen con el receptor/decodificador original de SCREEN; conservar evidencia de transformación RGB888 a RGB565 BE derivado, no framebuffer crudo ni paquetes Big Screen. Registrar prueba Android separada de prueba JVM, y ambas separadas de USB físico. Referenciar resultados en #206 y el registro central; no copiar binarios upstream a Git ni publicar información privada.

## Límites
Estado SCREEN_LAB_QUERY_AND_LCD_READBACK_VERIFIED. No afirmar autenticación autónoma de cada módulo, acceso a nueve perfiles desde E06, retorno de audio arbitrario, stream LCD continuo, compatibilidad USB real, sincronización live, custodia permanente ni integración universal en main. El emulador sigue en ramas candidatas y los artefactos caducan. No se modifica la APK 032 ni la rama de producto congelada. Si el canal no está disponible, informar el bloqueo con evidencia, no construir un emulador independiente ni simular resultados.
