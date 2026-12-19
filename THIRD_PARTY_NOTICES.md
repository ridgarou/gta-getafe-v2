# Fuentes y avisos de terceros

## Territorio

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · [Open Database License 1.0](https://opendatacommons.org/licenses/odbl/1-0/). La instantánea del 19 de diciembre de 2026 a las 06:00 UTC se ha filtrado, recortado y convertido a coordenadas locales. Se han añadido clasificaciones, alturas y anchuras estimadas, grafos y navegación. La parte de base de datos derivada se ofrece bajo ODbL 1.0 en `osm-derived.json` y los ficheros de cartografía de la región, junto con la consulta y el procedimiento de transformación. [Descargas y oferta pública de la base](https://github.com/ridgarou/gta-getafe-v2/releases).

Obra derivada de MDT05-cob1 2008-2015 CC-BY 4.0 [scne.es](https://www.scne.es/productos.html). Fuente de elevaciones IGN / CNIG, [licencia Creative Commons Reconocimiento 4.0](https://creativecommons.org/licenses/by/4.0/). Se han aplicado selección espacial, interpolación, cambio de origen y triangulación. La atribución no implica respaldo de los proveedores.

La comparación local opcional utiliza datos de la Dirección General del Catastro (Ministerio de Hacienda), autora y propietaria de la información. Los archivos catastrales y el modelo de estudio se excluyen de la distribución. El catálogo fotográfico guarda la autoría, la licencia, la fecha y el enlace de cada referencia. No se distribuyen fotografías como texturas.

## Visor

El HTML incluye Three.js 0.187.0, GLTFLoader y módulos necesarios de la misma distribución. Se mantiene la licencia íntegra en los créditos del visor y en [el aviso MIT](Assets/Licenses/three-MIT.txt). Los rótulos propios usan texto rasterizado con la fuente predeterminada de Pillow. No se adjuntan ficheros de fuentes.

## Herramientas que se instalan por separado

| Dependencia | Licencia o aviso principal |
|---|---|
| NumPy 2.3.5, Shapely 2.1.2 y tifffile 2025.10.16 | BSD-3-Clause, además de los avisos de los componentes binarios de cada wheel como GEOS |
| pyproj 3.7.2 y PROJ | MIT y avisos de datos de PROJ |
| Pillow 13.0.0, certifi 2026.11.20 | MIT-CMU y MPL-2.0 respectivamente |
| Ruff, esbuild y Prettier | MIT |
| Khronos glTF Validator y Playwright | Apache-2.0. Consultar avisos del navegador y dependencias de automatización |
| Blender | GPL. Aplicación separada usada para evaluar el GLB y producir vistas |

Los instaladores consultan sus propios proveedores. Las dependencias se fijan en los ficheros de requisitos y package-lock. Si en el futuro se redistribuyen herramientas, revisar también avisos transitivos antes de hacerlo. El repositorio público no contiene Unreal Engine ni paquetes de recursos Epic. La licencia definitiva del material propio sigue pendiente.
