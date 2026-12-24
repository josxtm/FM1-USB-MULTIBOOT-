# NEXUS v1.0-pre2 — prueba de paquete limpio y rollback

Fecha 2026-12-24 UTC. Resultado de reproducción del ZIP candidato:
- FM1-NEXUS-v1.0-pre2-CONSOLIDADO.zip: 156797 bytes, SHA-256
  beea7ef9f2b5cb2efb6e6a3a7e230ea08b28aaea79b83ab7f3ea108feed7cde4.
- Manifiesto interno DISTRIBUTION.json: SHA-256
  6533610f531f73725fddccee6ad8cdd4b3927fb43eb4b675b4bfb5a13188fc40.
  Este pin se publica en el registro externo de entrega; no es firma.
- 91/91 entradas ZIP con CRC correcto; 90/90 miembros declarados y bytes
  iguales a las fuentes locales verificadas. No se incluyen recursos privados.
- Extraído a un directorio nuevo limpio por el productor, sin sobrescribir
  pre1 o 0.5.0-dev. Doctor devuelve PACKAGE_CONTENT_MATCHED, 90/90 miembros,
  431891 bytes declarados, runtime Linux/Python 3.12.16; Node descubierto
  (no ejecutado por doctor). Diagnóstico antes y después idéntico, hashes
  de entradas intactos. Doctor no verifica archivos extra; el ZIP preparado
  sí cotejó la lista de entradas. No autentica la procedencia ni prueba
  seguridad de un checkout hostil.
- Ejecución desde el directorio limpio de **137/137 métodos por modo**
  normal y -O, mismas pruebas: 26+14+20+19+16 del piloto, 22 de pre1 y 20
  nuevas de pre2. Node 24.24.0 para pruebas timing; jsonschema 4.26.0 QA.
  No son 274 métodos distintos ni 137 integraciones. Los 20 nuevos
  corresponden al endurecimiento específico de la distribución; el resto
  es una regresión justificada por el empaquetado.
- Reversión local: ZIP original 0.5.0-dev y delta pre1 retenidos con sus
  SHA históricos intactos 55bf5b3c88e82b1de117aaebc8b373a3b424b2bfe2386c6b881fcbb34781edfa
  y d08b0445a02f5986783c3b3e1284bb6b7542fba0df0f318300bf20ffc8827802.
  Entrada anterior invocada con status LOCAL_CANDIDATE, versión 0.5.0-dev.
  No se ha instalado servicio, cambiado configuración ni escrito en módulos.
  No hay rollback de firmware, solo regresar al directorio anterior.

Los logs de esta reproducción se registran **después** de construir el ZIP
para no introducir autorreferencias en su manifiesto. El ZIP contiene código,
docs previas y fixtures públicos fijados, no el presente certificado postbuild.
La copia publicada en PR conserva el mismo código pre2.

## Dictamen
GO empaquetado y QA local para revisión independiente. Refuerza V1-01 y
V1-08; no ratifica A00–A09. La distribución es candidata local, no RC1,
release ni integración operativa. NO-GO producción. No se hicieron
pruebas de red aislada, motores, Windows, Android, hardware ni acceso a datos
reales. N2-R1, N3-R1, N4-R1 y admisión de Dirección siguen condicionadas.
No cambiar otros módulos, permisos, programación ni workflows.
