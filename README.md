# Getafe World Builder · GTA Getafe V2

Un generador geográfico y un primer recorrido interactivo por el centro de Getafe, Madrid. El objetivo del proyecto es un mundo abierto original de escala real para Windows x64 en Unreal Engine 5. **La entrega actual es técnica**. Aún no hay una compilación del juego en Windows verificada.

[Descargas](https://github.com/ridgarou/gta-getafe-v2/releases) · [Estado y evidencias](Docs/Development/PROJECT_STATUS.md) · [Hoja de ruta](ROADMAP.md) · [Incidencias](https://github.com/ridgarou/gta-getafe-v2/issues) · [Pruebas](https://github.com/ridgarou/gta-getafe-v2/actions)

[![Postales del Centro en el visor, frente al Ayuntamiento de Getafe](Docs/Mapping/FidelityReports/Centro/Visor/plaza.png)](Docs/Mapping/FidelityReports/Centro/README.md)

[Galería de 22 vistas](Docs/Mapping/FidelityReports/Centro/README.md) · [Comparativa de fachadas](Docs/Mapping/FidelityReports/CENTRO.md) · [Instalación](Tools/Packaging/INSTRUCCIONES.md)

## Pasear por el Centro

**[Descargar el visor HTML · 27,25 MB](https://github.com/ridgarou/gta-getafe-v2/releases/download/v0.1.0-alpha.1/Getafe-Centro.html)** · [Mapa y GLB](https://github.com/ridgarou/gta-getafe-v2/releases/download/v0.1.0-alpha.1/Getafe-Mapa.zip) · [Sumas SHA-256](https://github.com/ridgarou/gta-getafe-v2/releases/download/v0.1.0-alpha.1/SHA256SUMS.txt) · [Versión técnica completa](https://github.com/ridgarou/gta-getafe-v2/releases/tag/v0.1.0-alpha.1)

Solo necesita el HTML para iniciar el paseo. Guarde el archivo y compare el resultado de `Get-FileHash .\Getafe-Centro.html -Algorithm SHA256` en PowerShell con el [registro de la entrega](Docs/Development/LAST_TECHNICAL_RELEASE.json).

El visor HTML reúne la escena 3D y sus datos en un documento local. Abra `Getafe-Centro.html` con un navegador moderno y WebGL 2. Puede caminar con **WASD**, mirar arrastrando, correr con **Mayús**, cambiar de cámara con **V**, abrir el mapa con **M** e iniciar **Postales del Centro** con **R**. La ruta visita la plaza de la Constitución, calle Madrid, Hospitalillo de San José, catedral de la Magdalena y teatro Federico García Lorca. [Controles y prueba sin conexión](Docs/Gameplay/PASEO.md).

| Piloto de 1 km² | Qué representa |
|---|---|
| 1.511 huellas, 63 partes y 117 patios | Construcción a partir de OSM con alturas medidas, por niveles o estimadas. Cuatro exteriores tienen recetas específicas provisionales |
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

## Colaborar y continuar

- [Fotografías que faltan](Docs/Mapping/VISUAL_REFERENCE_REQUESTS.md) y [catálogo de observaciones](WorldData/references/centro.json).
- [Especificación](PROJECT_SPEC.md), [arquitectura](Docs/Architecture/README.md), [ADR](Docs/ADR/README.md) e [investigación](Docs/Research/README.md).
- [Guía para agentes](AGENTS.md), [objetivos verificables](GOALS.md), [continuación](Docs/Development/NEXT_STEPS.md), [limitaciones](Docs/Development/KNOWN_ISSUES.md) y [cambios](CHANGELOG.md).
- [Contribuciones](CONTRIBUTING.md), [seguridad](SECURITY.md), [presupuestos y CI](Docs/Infrastructure/README.md) y [derechos](Docs/Licensing/README.md).

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. Obra derivada de MDT05-cob1 2008-2015 CC-BY 4.0 [scne.es](https://www.scne.es/productos.html). [Avisos y oferta de los datos derivados](THIRD_PARTY_NOTICES.md). Los derechos de terceros se mantienen. El titular aún no ha elegido una licencia para el trabajo propio. Proyecto independiente, con nombre provisional y sin recursos de Rockstar Games.
