# FM1 EMULATOR STORAGE — repositorio operativo público

Rama independiente del servicio canónico `emulator-qa`; no es nuevo nodo, autoridad ni destino. No fusionar a main. Solo materiales públicos redistribuibles y código propio sanitizado. No incluir archivos del almacén privado, snapshots del usuario, evidencias privadas, credenciales ni firmware comercial. Los respaldos privados siguen sujetos a FM1-CENTRAL-ARCHIVE v1.4.

`MASTER-INDEX.json` fija origen, tamaño, SHA-256 y estado. Una entrada PENDING no es un archivo almacenado. `TESTS/bytes-0-255.bin` es un fixture sintético con todos los valores de byte, sin material de terceros. Permite comprobar transporte binario del conector. No es el motor FM1 ni un firmware.

Motor v0.6.0: licencia MIT upstream en LICENSES; revisar avisos de dependencias del binario antes de publicación. Felucca GPLv3: revisión de fuente correspondiente, SDK y avisos por componente antes de redistribuir. Los paquetes originales no se han publicado en esta rama. Adquisición desde releases oficiales con SHA fijado; no usar URLs privadas. No modificar workflows, agentes, firmware o hardware. Bluetooth/Wi-Fi aplazados.
