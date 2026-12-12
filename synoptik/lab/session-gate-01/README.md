# SYNOPTIK LAB — SESSION-GATE-01
2026-12-12 · Dirección técnica · referencia para INTEGRATION-01. CODEXJOS permanece PAUSED. No cambia app, motor, contrato, diseño o ramas de otros agentes. Base 7f16dfbe8a4b90da47595cd812eee27084e67aa1. Contrato exacto #210 @ 5e3f1dadb977bf659f2d8e780415a78f0e4ef425.

## Evidencia local
Kotlin/JVM, 23/23 checks PASS ejecutados con el contrato cuya huella coincide con el README de #210. SHA256:
- OpticalContract.kt (obtener de #210, no duplicado aquí): 7560c087bb954b0fd267f024a3e2cfc576c1cc7b54a37ca3a38754cf1ff8a753
- SessionGate.kt: cb17622a5c65f9ca239f47181229801f8079983f6a9fe4985676dd6263c0f4e5
- GateTest.kt: 39cdf4340fd8b296c35250e158a62777c40b596a341cfc4d7ad6bcd287d522d3

Desde la carpeta del laboratorio, con el commit del contrato disponible localmente:
```sh
git show 5e3f1dadb977bf659f2d8e780415a78f0e4ef425:synoptik/contracts/v0.1/OpticalContract.kt > /tmp/OpticalContract.kt
echo '7560c087bb954b0fd267f024a3e2cfc576c1cc7b54a37ca3a38754cf1ff8a753  /tmp/OpticalContract.kt' | sha256sum -c
kotlinc /tmp/OpticalContract.kt SessionGate.kt GateTest.kt -include-runtime -d /tmp/session-gate-test.jar
java -jar /tmp/session-gate-test.jar
```
Si no se tiene el commit, obtener primero la revisión exacta de #210 mediante git fetch. No sustituir por una versión nueva sin revisar.
 
## Integración propuesta para CODEXJAV
Adaptador de metadatos de referencia, no producción: un único propietario serializado controla generación, observaciones y autorización de dibujo. Al parar cámara, cambiar fuente, cambiar formato o pasar a un lifecycle que invalida sesión: stop antes de cerrar recursos; los callbacks antiguos conservan su token y se descartan. Al iniciar sesión: start. El productor debe etiquetar los píxeles desde su observación real; nunca fabricar una clave en el instante de dibujo para una textura anterior. Publicar observación y textura de forma coherente, no ocultar cada panel a cada callback de entrada si no hay salida nueva. Evaluar render también con temporizador/redibujado sin callbacks usando reloj monotónico compartido; retirar textura cuando no autorizada. DEGRADED fresco lleva aviso y no etiqueta LIVE sin calificación. Si A se pierde, B conserva su propia autorización. No renovar timestamps en cuadros repetidos.

Límites: no prueba concurrencia, ownership/liberación de Bitmap/Mat, temporizadores Android, rendimiento, cámara ni oclusión. No resuelve repetición de contenido: la detección del motor y señal de captura deben evaluarse aparte. El método authorizedKey es una referencia del resultado esperado, no mecanismo para legitimar píxeles arbitrarios. Render debe ocurrir en el mismo propietario serializado o con un snapshot atómico equivalente; Compose debe invalidar el frame realmente visible, no solo el modelo. La app debe mantener IDs de panel autorizados y acotar su conjunto; el helper no impone un máximo. Rechazo de generación/orden se hace por panel; secuencia de entrada y buffers siguen responsabilidad del capturador. Un cambio de configuración/calibración requiere invalidar la generación si puede dejar resultados en vuelo incompatibles. No modificar política #210 sin coordinación. Umbral inicial de 500 ms, no latencia óptica acreditada. No se genera APK ni se cierra ninguna fase.

DOTJOS: reproducir 23 checks y revisar integración real. DOTJAV: preservar aviso de degradación y distinción REPLAY/USB. CODEXJAV: decidir si reutiliza helper o implementa equivalente en su rama; añadir pruebas Android y control de recursos. No duplicar código de producción.
