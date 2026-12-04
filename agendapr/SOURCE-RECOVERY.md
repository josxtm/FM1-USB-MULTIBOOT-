# Recuperación del código fuente original de Agenda

## Fuente exigida

Site privado original: https://fm1-module-dashboard.honedlapis5.chatgpt.site/
La revisión citada en documentación de Agenda es adc571e719b9038c0d4f2888d1967aa7dd295206; no presupone que sea la última. Recuperar la revisión vigente y conservarla intacta. Exportar ZIP de proyecto o HTML original autocontenido, con CSS, JS, SVG, imágenes, fuentes y datos necesarios. No sustituir por captura, HTML reconstruido ni clon visual.

## Cómo recibir el original

Solicitar al hilo de creación del Site una exportación autorizada del código vigente, no una nueva generación. Si existe exportación, adjuntar el archivo original a la conversación privada de AgendaPR. Confirmar revisión de origen, lista de recursos y fecha de exportación. No enviar cookies, contraseñas, tokens ni claves. No alterar o republicar el Site.

## Inventario local

Guardar el archivo privado fuera de GitHub, por ejemplo en agendapr/private-source/. Crear local-inventory/ y ejecutar desde agendapr/:

    python3 tools/source_inventory.py private-source/Agenda-original.zip --out local-inventory/source.json

Si hay varias entradas HTML, indicar la verdadera con --entry. Si hay SHA-256 independiente del exportado, indicar --expected-sha256. El inventario comprueba rutas, tamaños, integridad de archivo y digest, sin extraer ni ejecutar el código. Los límites de 100 MiB y 10000 miembros son provisionales de seguridad, no una restricción del original. No publicar el ZIP ni inventario privado. El gitignore es defensa accidental, no un control de autorización.

## Puertas posteriores

1. Revisar origen y revisión con evidencia independiente; un hash por sí solo no autentica el origen.
2. Inspeccionar todas las dependencias y recursos externos, permisos y datos sensibles.
3. Ejecutar el mismo código sin modificaciones en entorno aislado; comparar con el Site original usando datos y viewport equivalentes.
4. Integrar únicamente el contenedor Android. Comparar nodos, paquetes, animaciones, conexiones, gestos y temas.
5. Validar fullscreen, restauración y refresco con datos reales. Ninguna APK hasta acreditar el original y la paridad.

No se entrega un nuevo renderer. No se toca VisorPR ni su automatización.
