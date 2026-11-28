# Genealogía de los firmwares

`firmware-lineage.json` registra las relaciones verificadas. `compatibility-matrix.json` cubre los 15 objetivos y separa Skiff de Atlatl. La familia de código se registra independientemente de la familia LCD. `catalog.json` mantiene filas diferentes para los paquetes Big Screen de origen externo.

| Familia de código | Relación y alcance |
| --- | --- |
| Felucca | Skiff utiliza Felucca y la revisión inicial de Atlatl deriva de Skiff. Sloop, X0X y Melodee documentan su ascendencia Felucca. El protocolo LCD depende de cada versión. |
| Plataforma | felucca-bsp extrae componentes de Felucca. fm1-base usa ese BSP. LOOM-8, CTL-1 y el AMB-1 actual dependen de fm1-base, según submódulos. La versión instalada se comprueba por separado. |
| Ambient | DUB-1 deriva de AMB-1. Nachtfahrt deriva de DUB-1. Nachtbar acredita ascendencia vía Tenor Sax con aportes de Hybrid Piano y Nachtfahrt. |
| Pendientes | DARK-1, GHOULBOX y JIANT tienen compilaciones V1 de terceros. El funcionamiento del editor en sus ediciones originales y las capacidades de Baud Girl VA y Hybrid Piano siguen pendientes de evidencia por versión. |

- [Atlatl y Skiff](https://github.com/LIkst4/skiff-atlatl/blob/2d4e390bc024640d7c8ca0621fc475363be7dd6e/README.md#L29-L40) · [Sloop](https://github.com/isod89/sloop-fm1/blob/bac9c05ea7627449405aa10e48da21d75b6c8c56/README.md#L1-L6) · [X0X](https://github.com/charlesvestal/fm1-x0x/blob/6515e77d978c23414c80162558532f0b4312dd4f/README.md#L34-L41) · [Melodee](https://github.com/keremimo/melodee/blob/73b54d4946c945a17b28bd99462dbaa07afecca2/README.md#L43-L48)
- [Base y BSP](https://github.com/charlesvestal/fm1-base/blob/faa386fd901d022e5fa3be01afd288ede59426e6/.gitmodules) · [LOOM-8](https://github.com/charlesvestal/fm1-loom/blob/c9b9712ddc815a3029e4fe1fe16d126848ff663b/README.md#L28-L41) · [CTL-1](https://github.com/charlesvestal/fm1-ctl/blob/e9c9c62895c48946ec21cbf3905cec1f7be62da9/.gitmodules) · [AMB-1](https://github.com/charlesvestal/fm1-amb/blob/da0047dc468a7f4f299e0d54fd12bac0c0c11a96/README.md#L40-L63)
- [DUB-1](https://github.com/sbegueria/fm1-dub/blob/f3ef9ed0d7c81d0057034d628f3470508b8a2fa4/README.md#L13-L18) · [Nachtfahrt](https://github.com/FartyPants/fm1-nachtfahrt/blob/f2de0d6f884d02ef29be58c010056224ef5dd98d/README.md#L55-L58) · [Nachtbar](https://github.com/FartyPants/fm1-nachtbar/blob/febc3117ee91b4c866dac82efd30653037a63010/README.md#L87-L94)
- [Compilaciones Big Screen](https://github.com/pfkellogg/fm1-big-screen-builds/blob/fd069205cd4e076b7a810458074aa4edea6c983a/README.md) · [Baud Girl VA en catálogo comunitario](https://github.com/aroum/fm1-custom-fw/blob/b4ef642f650fadfc358bb252bfc9bfd99befae40/README.md#L180)
