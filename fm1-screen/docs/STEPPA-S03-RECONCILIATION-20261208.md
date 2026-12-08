# SCREEN S03 — reconciliación con rama vigente

Fecha UTC: 2026-12-08. Candidata de integración, sin fusión ni publicación de APK oficial.

Base actual fijada: a941e47c5d623d945e1b71fa10674e31ee38041c. Fuente S03 aceptada offline: #149, 0232db4098bcd7cc237010a33b5899dd8ca1c3d2, base original e8c171b74c38ea83741f8a906e221286ae263b24. La PR antigua figura no fusionable tras avanzar la base. El único fichero solapado, SettingsAppearance.kt, tiene exactamente el mismo blob en ambas ramas (fdc7238f4f586bd8daa31b7ba3bbcaa1f74ed528). Se conserva el de base, incluido su arreglo de Muestras. Los siete archivos restantes de S03 se trasladan sin cambiar sus bytes: en cada caso la base actual es igual a la base original o el archivo no existía en ambas. README vigente y todos los demás archivos se conservan. No se resuelve un conflicto por sobrescritura de cambios ajenos.

Evidencia histórica #149: CI 47943935162 y endurance 47964554431 PASS; no son ejecuciones de esta nueva candidata. Se requiere CI normal del nuevo SHA y revisión de integración. No modificar workflow para forzar pruebas, no TX físico, no cambios firmware/bootloader/QueryGate. Si el CI no se dispara, registrar pendiente. No fusionar ninguna PR automáticamente.
