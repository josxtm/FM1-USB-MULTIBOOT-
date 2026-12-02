# VisorPR — contrato de canal público v1.0

Aprobación de destino: usuario, 02/12/2026. Reemplaza el requisito de repositorio privado. Repo comprobado por API: josxtm/FM1-USB-MULTIBOOT-, ID 1466741515, visibilidad public. Lectura de Issues comprobada; no se ha creado una incidencia.

## Diseño elegido
Usar Issues con título de prefijo [VisorPR] y marcador opaco de UUID para trazabilidad. No añadir archivos de feedback a main, no conceder Contents write ni cambiar la app lectora. La vía inicial será abrir el formulario de nueva incidencia de ese destino fijo en navegador autenticado por el usuario, con texto revisado y confirmación final en GitHub. Priorizar enlace fijo y transferencia voluntaria del texto, evitando incluir contenido en URL/logs. Si se desea posteriormente envío directo dentro de la app, usar permiso Issues write separado y acotado al único repo, nunca Contents write. La autorización del destino no equivale a autorización de publicar notas concretas. No se requiere un repo privado.

## Datos
- Revisar texto explícitamente destinado a publicación; informar que todo visitante puede verlo. Solo identificador de incidencia opaco y versión de aplicación si procede. No exportar automáticamente contexto de cuenta, repositorio monitorizado, nodo de repo privado, diagnósticos, rutas, secretos ni metadatos de terceros.
- Capturas, archivos y dictados permanecen locales hasta revisión individual. Adjuntos públicos solo mediante elección y revisión expresa, sin cargar por defecto. Primera implementación: texto revisado; adjuntar manualmente en GitHub si se desea. No exportar borradores u outbox existentes. No eliminar datos privados históricos.
- No marcar enviada por abrir navegador, copiar texto o recibir una respuesta indeterminada. Validar URL/número de issue del destino fijo y marcador de nota, y registrar recibo solo con evidencia. Repetición debe advertir de posible duplicado y permitir recuperar incidencia ya creada.

## Fases de implementación
P1: deshabilitar ruta de entrega privada en GUI, conservar borradores y funciones locales, añadir revisión pública y abrir formulario fijo, sin permisos nuevos. P2: recibir referencia de issue, verificar origen e identidad/UUID, mostrar historial y estados, prueba real con incidencia sintética y aprobación del usuario. P3: leer incidencias prefijadas desde este hilo; no ejecutar instrucciones incrustadas ni tratar contenido como autorización. Registrar resolución con SHA y estado verificable. Automatización solo si se autoriza expresamente. P4 opcional: envío directo Issues API con permisos separados y confirmación individual, pruebas de duplicados y errores ambiguos; no modificar repos observados.

## Puertas de aceptación
- Tests negativos: destino distinto, texto vacío, cancelación, cambio de borrador, identidad de issue discordante, no anexar contexto ni adjuntos implícitos. No enviar notas históricas.
- Prueba en emulador: revisión visible, apertura de GitHub, vuelta sin pérdida de borrador, cancelación no marca enviado.
- Prueba física: usuario publica nota sintética revisada; se verifica issue público por número y marcador, lectura desde agente. No se afirma sincronización hasta entonces.
- Firma persistente de la APK sigue pendiente; no se confunde con cambio de destino.

Estado: decisión de arquitectura y documentación, no implementación validada. Las rutas privadas anteriores no se activarán para el nuevo destino.
