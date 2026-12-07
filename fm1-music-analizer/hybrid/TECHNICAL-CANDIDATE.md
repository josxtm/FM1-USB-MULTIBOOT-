# FM1 MUSIC ANALIZER — HYBRID ENGINE v2.78 TECHNICAL CANDIDATE

Estado: candidata técnica para revisión, NO maestro integrado ni versión musical certificada. No contiene WAV, MIDI privados, pesos ni ZIP maestro. La integración privada y sus pruebas son responsabilidad de ChatGPT. `confidence:null`, `BLOCKED_FOR_SELECTION`; ninguna corrección experimental se activa automáticamente.

## Instalación y ejecución

En Linux x86-64, Python 3.12 y entornos aislados: seguir `RUN-ONNX.md`, `requirements-onnx-lock.txt` y `requirements-dettato-lock.txt`. Se necesita obtener cada modelo por separado y verificar su SHA-256. La instalación requiere dependencias y pesos disponibles localmente; una instalación sin acceso a red solo es posible si ya se dispone de todos los paquetes y modelos autorizados. No se ha certificado aislamiento de red de bibliotecas nativas. La resolución oficial de Basic Pitch 0.4.0 en Python 3.12 exige TensorFlow; el entorno ONNX ensayado instala Basic Pitch sin dependencias y no supera `pip check` oficial. Ver licencias y derechos de cada dependencia, modelo y archivo de entrada; la licencia global del repositorio no se presupone.

Para analizar un WAV con modelo ONNX instalado localmente, usar `pipeline.py entrada.wav --engine basic-pitch --model MODELO.onnx --sha256 HASH --out salida.zip`. Para Dettato usar `--engine dettato` con manifiesto y pesos ya verificados, tal como indica `RUN-ONNX.md`. La ruta de salida no debe existir y el sistema de archivos debe admitir enlaces duros. Las salidas contienen eventos JSON/CSV/MIDI, informe, cuarentenas y procedencia. La exportación MIDI se abstiene por evento ambiguo y conserva el original en JSON/CSV; valores predeterminados de reproducción quedan identificados. El final detectado no equivale automáticamente a MIDI Note Off ni a final audible.

## Perfiles

Operativo: selección manual y explícita de Basic Pitch o Dettato; validación WAV, inferencia stock, límites físicos, cuarentena y exportación. Experimental separado: observador Dettato, trazas de activación Basic Pitch, diagnósticos ONNX, PHASE y propuestas atómicas. Ninguna propuesta cambia el baseline. FAST/BALANCED/MAX PRECISION son planes experimentales definidos en `profiles.py`; no prueban una selección automática ni superioridad musical.

## Pruebas y reversión

Con dependencias QA de `requirements-qa-lock.txt` instaladas sobre el entorno del motor: `python -m unittest discover -s fm1-music-analizer/hybrid/tests -v`. Las pruebas pesadas bajo `tests_heavy/` requieren recursos/modelos y son optativas. `qa_e2e_synthetic.py` genera sus señales en un directorio nuevo y necesita un modelo local; no es prueba de precisión sobre canciones reales. El inventario `CANDIDATE-MANIFEST.json` contiene SHA-256 y tamaño de cada archivo del paquete; verificarlo antes de usarlo. El paquete se puede retirar por completo sin tocar la fuente ni el maestro. Para integración incremental y rollback por lote, consultar `PRIVATE-TRANSFER.md` y `V278-INTEGRATION.md`.

Linux x86-64 CPU se ha probado; Raspberry Pi, Android y navegador offline no han sido certificados. La falta de precisión en reataques y la ausencia de calibraciones aceptadas impiden certificar objetivos del 95 % o 100 %.

## Instalación offline Linux x86-64 / Python 3.12 (fase 15)

Preparar previamente, por canales autorizados, las 42 wheels indicadas en `OFFLINE-WHEELS-LINUX-X86-64-PY312.sha256`, el modelo ONNX por separado y al menos 1 GiB libre. El archivo de hashes describe wheels de una realización concreta; una wheel recompilada puede tener otro hash. La preparación de la wheel `pretty_midi==0.2.10` exigió construir desde fuente, con herramientas y dependencias disponibles en línea. No se redistribuyen wheels ni modelo aquí. La instalación y ensayo verificados usan `unshare -Urn` para aislar la red, pero el instalador no crea por sí mismo ese aislamiento:

```sh
unshare -Urn python3.12 fm1-music-analizer/hybrid/install_offline.py --wheelhouse /ruta/wheels --manifest fm1-music-analizer/hybrid/OFFLINE-WHEELS-LINUX-X86-64-PY312.sha256 --venv /ruta/venv-nuevo --model /ruta/modelo.onnx --model-sha 2c3c1d144bfa61ad236e92e169c13535c880469a12a047d4e73451f2c059a0ec
```

La instalación usa solo wheels fijadas y no sobrescribe un entorno existente. `pip check` informa TensorFlow ausente porque el wheel de Basic Pitch lo declara: esta ruta es ONNX parcial, no instalación oficial completa. Para rollback eliminar solo el venv nuevo. Sin wheelhouse, modelo y dependencias del sistema ya autorizados, la operación offline queda bloqueada.
