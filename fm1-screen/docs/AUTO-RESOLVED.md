# AUTO-RESOLVED v1.3 en FM1 SCREEN

Protocolo interno de desarrollo y resolución, no una función de la APK ni un permiso de comunicación con el instrumento. [Guion maestro integrado](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/docs/fm1-practice/fm1-practice/knowledge-base/AUTO-RESOLVED.md) · [Responsabilidades](https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/docs/fm1-practice/fm1-practice/knowledge-base/MODULE-RESPONSIBILITIES.md).

En cada ciclo autorizado: recuperar revisión/PR/CI y último efecto; seleccionar tarea local ejecutable; clasificar fallo; intentar una alternativa segura acotada; continuar trabajo independiente si persiste bloqueo; validar y registrar resultados con evidencias. No repetir efectos inciertos ni ampliar permisos.

SCREEN conserva su responsabilidad de visualización. Si falta información de compatibilidad, consulta ANALIZER y coordina la dependencia mediante CHOCOR; mientras, trabaja con capturas, fixtures, parser/render o pruebas propias. No certificar compatibilidad física por documentación. No enviar nuevos comandos ni modificar firmware, bootloader o hardware. Mantener [seguridad](../SECURITY.md).

Cada ciclo conserva sus instrucciones y frecuencia actuales. La existencia de este documento no prueba por sí sola que la automatización haya ejecutado correctamente el protocolo; la certificación individual requiere evidencia del ciclo ordinario. La documentación se actualiza con [el procedimiento de mantenimiento](DOCUMENTATION.md), sin automatización nueva.
