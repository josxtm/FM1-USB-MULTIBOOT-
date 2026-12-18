# Inferencia local Basic Pitch ONNX

En Linux x86-64 con Python 3.12 se verificó la instalación siguiente en entorno aislado. Basic Pitch 0.4.0 declara TensorFlow <2.15.1 para Python 3.12, que pip no pudo resolver. Se instaló el wheel sin dependencias y solo los requisitos para ONNX; `pip check` advierte de TensorFlow ausente. No es una instalación soportada por el resolvedor oficial para este Python. El código y modelo del paquete se distribuyen bajo Apache-2.0; consultar licencias de dependencias y datos por separado.

```sh
python3.12 -m venv /tmp/fm1-onnx
/tmp/fm1-onnx/bin/pip install 'setuptools==80.10.2'
/tmp/fm1-onnx/bin/pip install --no-deps 'basic-pitch==0.4.0'
/tmp/fm1-onnx/bin/pip install -r fm1-music-analizer/hybrid/requirements-onnx-lock.txt
MODEL=/tmp/fm1-onnx/lib/python3.12/site-packages/basic_pitch/saved_models/icassp_2022/nmp.onnx
sha256sum "$MODEL"
/tmp/fm1-onnx/bin/python fm1-music-analizer/hybrid/pipeline.py entrada.wav --model "$MODEL" --sha256 2c3c1d144bfa61ad236e92e169c13535c880469a12a047d4e73451f2c059a0ec --out salida.zip
```

La huella es del modelo incluido en el wheel 0.4.0 que se usó en la prueba, no una firma independiente del editor. No se publica el modelo. El resultado ZIP contiene transcripción original JSON/CSV/MIDI, consenso y metadatos. La ruta de salida no se sobrescribe y se publica mediante enlace duro después de finalizar el ZIP: si el sistema no admite enlaces duros falla sin publicar. Una interrupción abrupta puede dejar un archivo temporal oculto. El MIDI usa valores de reproducción aproximados cuando faltan Note Off o velocidad; cada valor y abstención se identifican en midi-provenance.json. El final detectado no es una medición de Note Off ni de final audible. Los eventos originales permanecen en el archivo aunque el consenso se abstenga. La evaluación `--reference` acepta eventos JSON del contrato y usa tono MIDI entero; para referencias en Hz y desviaciones microtonales utilizar mir_eval directamente.

Basic Pitch ONNX y Dettato se seleccionan explícitamente. Dettato requiere dependencias y pesos locales y se ha ejecutado en Linux x86-64; no se ha certificado en Android ni navegador. No se ha certificado aislamiento de red a nivel del sistema ni portabilidad de escritura en Android. Sin archivo de entrada maestro autorizado no se puede aplicar la corrección STAB al motor ni producir v2.78.

## Dettato CPU y comparación conservadora

En Linux x86-64/Python 3.12 se instaló en un entorno separado `torch==2.6.0+cpu` desde el índice oficial de PyTorch y las versiones fijadas en `requirements-dettato-lock.txt`. Las cuatro tarjetas oficiales declaran Apache-2.0; revisar también restricciones de fuentes de entrenamiento antes de distribuir. `fetch_dettato.py` descarga cuatro revisiones fijadas y verifica SHA-256 de cada archivo contra `DETTATO-MANIFEST.json`. No se incluyen pesos ni audio en el repositorio.

```sh
python3.12 -m venv /tmp/fm1-dettato
/tmp/fm1-dettato/bin/pip install torch==2.6.0 --index-url https://download.pytorch.org/whl/cpu
/tmp/fm1-dettato/bin/pip install -r fm1-music-analizer/hybrid/requirements-dettato-lock.txt
python fm1-music-analizer/hybrid/fetch_dettato.py /ruta/nueva/pesos
/tmp/fm1-dettato/bin/python fm1-music-analizer/hybrid/pipeline.py entrada.wav --engine dettato --model /ruta/nueva/pesos/manifest.json --sha256 0aaffa4a736ec77bd4085903f7fa08aad3db5b5109b84266623bcee888fd9e52 --out dettato.zip
python fm1-music-analizer/hybrid/combine.py basic-pitch.zip dettato.zip --out combinado.zip
```

La combinación exige el mismo hash WAV, conserva ambos resultados y utiliza intacto el primer motor como salida de referencia. El consenso queda separado y no promueve propuestas. En MIDI se conserva el programa GM cuando existe evidencia con procedencia; si se desconoce se declara el valor de reproducción aproximado en la procedencia. Los nombres originales y la condición de percusión se conservan. El experimento con sockets Python bloqueados no prueba aislamiento de red de librerías nativas.
