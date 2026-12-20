# Getafe World Builder · GTA Getafe V2

Un generador geográfico y un primer recorrido interactivo por el centro de Getafe, Madrid. El objetivo del proyecto es un mundo abierto original de escala real para Windows x64 en Unreal Engine 5. **La entrega actual es técnica**. [G05.1](GOALS.md#contrato-de-g051) está completado. La [prueba de siete celdas](Tools/Unreal/README.md#repetir-la-prueba-sobre-el-mapa-publicado) prepara la importación en Unreal. Aún no hay una compilación del juego en Windows verificada.

[Descargas](https://github.com/ridgarou/gta-getafe-v2/releases) · [Estado y evidencias](Docs/Development/PROJECT_STATUS.md) · [Hoja de ruta](ROADMAP.md) · [Incidencias](https://github.com/ridgarou/gta-getafe-v2/issues) · [Pruebas](https://github.com/ridgarou/gta-getafe-v2/actions)

[![El portal del Hospitalillo de San José en el visor de Getafe Centro](https://github.com/ridgarou/gta-getafe-v2/releases/download/v0.1.0-alpha.3/Getafe-Centro.png)](https://github.com/ridgarou/gta-getafe-v2/releases/tag/v0.1.0-alpha.3)

[Comparar 12 vistas y ver 20 capturas](https://github.com/ridgarou/gta-getafe-v2/releases/download/v0.1.0-alpha.3/Getafe-Vistas.zip) · [Informe de las cinco zonas](Docs/Mapping/FidelityReports/PORTADA.md) · [Galería histórica de alpha.1](Docs/Mapping/FidelityReports/Centro/README.md) · [Instalación](Tools/Packaging/INSTRUCCIONES.md)

## Pasear por el Centro

**[Descargar el visor HTML · 30,23 MB](https://github.com/ridgarou/gta-getafe-v2/releases/download/v0.1.0-alpha.3/Getafe-Centro.html)** · [Mapa y GLB](https://github.com/ridgarou/gta-getafe-v2/releases/download/v0.1.0-alpha.3/Getafe-Mapa.zip) · [Sumas SHA-256](https://github.com/ridgarou/gta-getafe-v2/releases/download/v0.1.0-alpha.3/SHA256SUMS.txt) · [Versión técnica v0.1.0-alpha.3](https://github.com/ridgarou/gta-getafe-v2/releases/tag/v0.1.0-alpha.3)

Solo necesita el HTML para iniciar el paseo. Guarde el archivo y compare el resultado de `Get-FileHash .\Getafe-Centro.html -Algorithm SHA256` en PowerShell con el [registro de la entrega](Docs/Development/LAST_TECHNICAL_RELEASE.json).

El visor HTML reúne la escena 3D y sus datos en un documento local. Abra `Getafe-Centro.html` con un navegador moderno y WebGL 2. Puede caminar con **WASD**, mirar arrastrando, correr con **Mayús**, cambiar de cámara con **V**, abrir el mapa con **M** e iniciar **Postales del Centro** con **R**. La ruta visita la plaza de la Constitución, calle Madrid, Hospitalillo de San José, catedral de la Magdalena y teatro Federico García Lorca. [Controles y prueba sin conexión](Docs/Gameplay/PASEO.md).

En exploración libre, pulse **M**, seleccione una parada y pulse **Ir al lugar**. Si está siguiendo la ruta, use antes **Quitar destino**. La estación tiene la marca **T** y se puede visitar sin recoger una postal. Para comparar cambios, extraiga el ZIP de vistas completo y abra `Comparar.html`.

| Cambio | Ver la malla actual |
|---|---|
| El portal del Hospitalillo ocupa el frente corto hacia calle Madrid | [Arco, puerta y balcón](https://github.com/ridgarou/gta-getafe-v2/releases/download/v0.1.0-alpha.3/Hospitalillo-ahora.png) |
| La plaza recupera la fuente cuadrada y el acceso al Ayuntamiento | [Plaza de la Constitución](https://github.com/ridgarou/gta-getafe-v2/releases/download/v0.1.0-alpha.3/Ayuntamiento-ahora.png) |
| Calle Madrid llega al cruce de Leganés y del Hospital de San José | [Paseo, esquinas y bajos](https://github.com/ridgarou/gta-getafe-v2/releases/download/v0.1.0-alpha.3/Calle-Madrid-ahora.png) |
| La escalinata del teatro conduce al frente retranqueado de ladrillo | [Teatro Federico García Lorca](https://github.com/ridgarou/gta-getafe-v2/releases/download/v0.1.0-alpha.3/Teatro-ahora.png) |
| La estación se ve al otro lado de Ferrocarril | [Getafe Central](https://github.com/ridgarou/gta-getafe-v2/releases/download/v0.1.0-alpha.3/Getafe-Central-ahora.png) |

| Piloto de 1 km² | Qué representa |
|---|---|
| 1.511 huellas, 63 partes y 117 patios | Cinco exteriores con receta propia, 146 alturas estimadas por plantas y 1.360 por tipología. Las fachadas siguen siendo provisionales |
| 432 tramos y 159 nombres | 33,4555 km de ejes, incluidas vías peatonales. La anchura suele ser una aproximación |
| MDT05, 616 a 643,25 m | Terreno de IGN / CNIG en ETRS89, con origen estable y celdas de 100 m |
| 124 puntos comerciales | Observaciones de cartografía. Los escaparates y nombres del escenario son ficticios |

El mapa sirve para exploración virtual. No tiene valor catastral ni es una guía de circulación o accesibilidad.

## Reconstruir desde las fuentes

Con Python 3.12 y Node 24, desde la raíz y con un entorno virtual activado, ejecute lo siguiente.

```bash
python -m pip install --only-binary=:all: --require-hashes -r WorldBuilder/requirements.txt
python -m Tools.AssetManagement fetch --snapshot
python -m WorldBuilder validate
python -m WorldBuilder process
python -m WorldBuilder generate
python -m WorldBuilder verify
python -m WorldBuilder report
npm ci --prefix Viewer --ignore-scripts --no-audit --no-fund
npm run validate --prefix Viewer
npm run walk --prefix Viewer
npm run build --prefix Viewer
```

La [versión de fuentes del piloto](https://github.com/ridgarou/gta-getafe-v2/releases/tag/fuentes-centro-v1.0.0) evita depender de la disponibilidad de Overpass. Para consultar los proveedores originales usa `python -m WorldBuilder download` en una caché nueva.

La escena está en `.world/output/getafe-centro/scene.glb` y el visor en `.world/viewer/Getafe-Centro.html`. Con las entradas ya descargadas puede usarse `python -m WorldBuilder download --offline --sources RUTA`. Un fallo de hash exige revisar la versión, sin desactivar las comprobaciones. Ver [adquisición, proyección, exportación y caché](Docs/Mapping/PILOT.md).

## Próxima prueba en Windows

El [diagnóstico de solo lectura y el lote de siete celdas](Tools/Unreal/README.md) permiten revisar el equipo y los datos antes de importar en Unreal. Ya se ha comprobado el código C++ de las coordenadas con [MSVC x64](https://github.com/ridgarou/gta-getafe-v2/actions/runs/50652961916) y [GCC](https://github.com/ridgarou/gta-getafe-v2/actions/runs/50652961890). Sigue pendiente la ejecución del proyecto dentro del editor y el empaquetado del juego.

## Colaborar y continuar

- [Fotografías que faltan](Docs/Mapping/VISUAL_REFERENCE_REQUESTS.md) y [catálogo de observaciones](WorldData/references/centro.json).
- [Especificación](PROJECT_SPEC.md), [arquitectura](Docs/Architecture/README.md), [ADR](Docs/ADR/README.md) e [investigación](Docs/Research/README.md).
- [Guía para agentes](AGENTS.md), [objetivos verificables](GOALS.md), [continuación](Docs/Development/NEXT_STEPS.md), [limitaciones](Docs/Development/KNOWN_ISSUES.md) y [cambios](CHANGELOG.md).
- [Contribuciones](CONTRIBUTING.md), [seguridad](SECURITY.md), [presupuestos y CI](Docs/Infrastructure/README.md) y [derechos](Docs/Licensing/README.md).

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. Obra derivada de MDT05-cob1 2008-2015 CC-BY 4.0 [scne.es](https://www.scne.es/productos.html). [Avisos y oferta de los datos derivados](THIRD_PARTY_NOTICES.md). Los derechos de terceros se mantienen. El titular aún no ha elegido una licencia para el trabajo propio. Proyecto independiente, con nombre provisional y sin recursos de Rockstar Games.
