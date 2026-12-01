# Arquitectura de FM1 PRACTICE

## Límites
El producto privado es un HTML offline distribuido en ZIP. El repositorio público contiene scripts, documentación y conocimiento autorizado; no reproduce íntegramente el maestro.

```mermaid
flowchart LR
  KB["Base central: practice-index.json"] --> I["Integrador UNICO"]
  M["Maestro privado autorizado"] --> I
  I --> V["Validación privada"]
  V --> Z["ZIP versionado: un HTML"]
  Z --> B["Navegador Android / iPad"]
```

| Componente | Responsabilidad |
|---|---|
| UNICO | Contenedor HTML con módulos gzip/base64 y navegación mediante iframe según ediciones documentadas. |
| Interfaz pedagógica | Aprender, Firmwares, Practicar y Producir; contenido, ejercicios, glosario y preferencias. |
| Índice PRACTICE | Selección por destino según contrato v2. El índice global no se importa directamente. |
| Integrador | `knowledge-base/integrate_unico.py`: nueva salida versionada, módulo añadido, enlaces exactos por firmware, huella y no-op opcional. |
| Validación | Integridad ZIP/HTML, rutas, sintaxis, interacción, audio y pruebas visuales; resultados distintos de QA física. |

El integrador preserva los módulos originales; agregar enlaces y un módulo documental no equivale a integrar semánticamente todos los apartados. La arquitectura de los recursos privados debe verificarse sobre la edición autorizada antes de modificarla.

[Contrato](knowledge-base/CONTRACT.md) · [Proceso](docs/BUILD.md) · [Pruebas](docs/TESTING.md).
