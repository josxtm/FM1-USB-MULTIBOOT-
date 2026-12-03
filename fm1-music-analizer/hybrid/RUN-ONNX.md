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

La huella es del modelo incluido en el wheel 0.4.0 que se usó en la prueba, no una firma independiente del editor. No se publica el modelo. El resultado ZIP contiene transcripción original JSON/CSV/MIDI, consenso y metadatos. La ruta de salida no se sobrescribe y se publica mediante enlace duro después de finalizar el ZIP: si el sistema no admite enlaces duros falla sin publicar. Una interrupción abrupta puede dejar un archivo temporal oculto. El MIDI usa el final detectado como fin de nota y velocidad 100 para reproducción cuando se desconoce; no son mediciones de Note Off o velocidad. Los eventos originales permanecen en el archivo aunque el consenso se abstenga. La evaluación `--reference` acepta eventos JSON del contrato y usa tono MIDI entero; para referencias en Hz y desviaciones microtonales utilizar mir_eval directamente.

La ruta actual ejecuta únicamente Basic Pitch ONNX. Dettato necesita dependencias y pesos locales y no se ha ejecutado. No se ha certificado aislamiento de red a nivel del sistema ni portabilidad de escritura en Android. Sin archivo de entrada maestro autorizado no se puede aplicar la corrección STAB al motor ni producir v2.78.
