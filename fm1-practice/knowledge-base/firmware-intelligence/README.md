# FM1 FIRMWARE INTELLIGENCE — FWI-001
Especialización de FIRMWARE LAB y consumidor de emulator-qa, no nuevo nodo ni destino CHO. Autorización propietario 14/12/2026. Candidato 0.1.0; no despliegue. Base docs/fm1-practice 1769349fe9b1656f9beb7a8b07b4cef4fa58882f; arquitectura main v1.5.0. Referencias #180, #224, #225, #226. Aplicar AGENTS.md, CONTRACT.md y FM1-CENTRAL-ARCHIVE.md. La orden del propietario permite la automatización específica FWI, no otros horarios o permisos.

## Operación
Consumir la instantánea del catálogo central, nunca efectuar una segunda consulta automatizada al Hub. Requiere manifiesto normalizado de ranking completo y autorizado (metric=hub_installs, coverage=complete, source_url y observed_at), con una fila por firmware y versión seleccionada, URL original HTTPS, licencia/permiso, SHA-256, hardware y número de instalaciones. No equiparar instalaciones con descargas. Si no hay ranking completo, registrar BLOCKED_RANKING; no inventar TOP 10. Los binarios se guardan exclusivamente en Dropbox privado por orden específica, nunca GitHub ni artefactos CI; no compartir enlaces privados. El archivo central v1.4 sigue aplicando a entregables propios elegibles, con incidencia de acceso por destino.

El operador autorizado suministra la raíz local sincronizada de Dropbox y manifiesto (no incluir rutas reales ni credenciales en Git). El candidato CLI comprueba los 10 primeros y los originales ya presentes en 01-ORIGINALS, verifica SHA-256 y tamaño y emite trabajos deterministas en 03-TEST-QUEUE. No descarga, no ejecuta firmware y no publica automáticamente en esta versión. Los trabajos llevan revisión de guion, hash, versión y hardware; solo se emiten si rights_verified es true. Un fichero inexistente queda WAITING_DOWNLOAD, hash erróneo BLOCKED_HASH. No se mueve ni altera el original. La descarga posterior se hará solo de los repositorios de autores por conector privado autorizado, sin sobrescribir versiones, con staging en cuarentena y verificación de bytes y lectura posterior. La cola se dispara por reconciliación periódica o evento del almacenamiento, mediante un único worker privado, no CI público. El controlador HEADLESS pendiente debe ejecutar los trabajos en aislamiento sin red, sin credenciales, sin dispositivos reales, con límites CPU/RAM/disco/tiempo, y entregar informes vinculados a job_id y hashes. No aceptar un emulador únicamente por disponibilidad de GUI.
 
```sh
python3 firmware_intelligence.py plan --manifest /private/ranking.json --root /private/synced-root
python3 firmware_intelligence.py score --report /private/result.json
python3 -m unittest discover -s . -p 'test_*.py'
```

El ranking no evalúa calidad musical. La puntuación piloto BB-001 utiliza siete métricas 0–100 verificadas; si alguna no es medible no se imputa cero ni se renormaliza. Repetir con semillas, tempo, patrones y motor fijados; distinguir software, hipótesis y prueba física. Véase [guion maestro](MASTER-PLAN.md).
