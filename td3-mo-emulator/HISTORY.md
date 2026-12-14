# Historial y changelog
## Unreleased — 2026-12-14
Añadido: estructura headless, guion F00–F10, contrato de capacidades, registro de candidatos, incidencias y tests de contrato. Base main 11d3ecb6d285c854a27979e99fe929cd6a28c0ad.
No hay release, binario, artefacto privado ni firmware. El motor y hardware no se ejecutan. Las pruebas deben registrarse con evidencia posterior; ausencia de registro = NO ACREDITADO. No se crea workflow ni se cambian permisos. 

## F00 — verificación local 2026-12-14
Fuente: 316d5b1b26190254e0a7be4196128052322c1c46. Copia local reconstruida a partir de lectura GitHub, verificada con git hash-object: __init__.py 3d907427d130c1466fe614eeba97ac9f643c30e2; __main__.py e668d57d7067714938341ca6e5a75f9506858418; test_contract.py 7e3d2a417119b67087ee9eb5ecea911135c28a3d.
Python 3.13.5; python -m unittest discover -s tests -v: 3 PASS, 0 FAIL, 1.680 s. python -m td3mo capabilities: JSON correcto, infrastructure_only, hardware_access=false, 10 capacidades planned. Motor, CI y hardware: no ejecutados. Fuentes candidatas: 9, JSON recuperado y parseado. F00 técnica validada localmente; alta central pendiente.
