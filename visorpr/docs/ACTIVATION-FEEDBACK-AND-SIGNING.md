# AVISO DE VIGENCIA (02/12/2026)
El usuario ha descartado repositorios privados. Los pasos de alta de repositorio privado y App B de este documento quedan históricos y no deben ejecutarse. La firma persistente sigue siendo necesaria. Nuevo destino y criterios: [PUBLIC-FEEDBACK-CHANNEL.md](PUBLIC-FEEDBACK-CHANNEL.md).

# Activación de Feedback privado y primera instalación

Prioridad A10/A11/A13. El código local, cola de envío revisada, autorizaciones separadas y readback existen, pero no hay evidencia E2E real. El 02/12/2026 GET de josxtm/VisorPR-feedback devuelve 404; no consta si falta el repo o el acceso. El conector disponible no permite crear repo, registrar GitHub Apps o gestionar secretos. No sustituir por un PAT amplio ni escribir a FM1 público.

## Pasos mínimos del propietario
1. Crear repo privado VisorPR-feedback (o conceder acceso si existe), inicializado con rama principal. Verificar que sea privado y que la cuenta/agente autorizado pueda leerlo. No introducir información de terceros en pruebas.
2. Configurar GitHub App A para lectura de repos autorizados: Metadata read, Contents read, Pull requests read, Checks read, Actions read, Issues read; activar Device Flow. Instalar solo donde corresponda. App B separada, únicamente en el repo privado: Metadata read, Contents read/write; Device Flow. No incluir client secrets ni tokens en fuente/README/chat. Identificadores de cliente públicos pueden configurarse en la app; el usuario autoriza por dispositivo.
3. Conservar clave persistente de firma bajo custodia del propietario. Candidato sin firmar validado: https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/46890445754/artifacts/15610175605 . Identidad com.josxtm.visorpr, versionCode 4, SHA commit 76142902ea988e9ef7ac6461fd3cc430f97f40a9, APK SHA256 9244f2af3412456cafd466ad8e68c9cd41a41215338293edcce10f1883bf9d00, run 46890445754. Firmar con tools/alpha_package.py de esa revisión y owner-sign, --expected-source/--expected-digest/--expected-run, además de --first-install o --expected-cert según exista instalación. No usar firma efímera del runner. No desinstalar para resolver incompatibilidad.
4. Instalar en Android, autorizar App A y B por separado, abrir nota sintética local, revisar manifiesto, confirmar envío al destino privado y verificar lectura remota por UUID/SHA. Repetir misma operación y comprobar ausencia de duplicados. Después confirmar recepción en este hilo con acceso autorizado. No habilitar automatización sin autorización explícita.

Bloqueos: acceso efectivo, clave persistente, Android físico y conexión real aún pendientes; no afirmar sincronización completada. Priorizar prueba física de la Alpha antes de más ciclos de optimización de emulador.
