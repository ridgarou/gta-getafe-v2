# Muestra de regresión de Getafe Centro

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Instantánea del 19 de diciembre de 2026 a las 06:00 UTC. [Versión, consulta, atribución y hashes](../../../WorldData/manifests/getafe-centro.lock.json).

Esta tabla derivada permite comprobar cruces, patios, distancias y nombres del recorte de 1 km² en cada PR sin nuevas solicitudes públicas. Solo se conserva la referencia inicial de regresión. Las ampliaciones y nuevas instantáneas de producción deben usar el Asset Manager y Releases. Las descargas de origen y los ficheros de ejecución se mantienen en cachés locales.

`red.jsonl` contiene una entidad por fila. Se han filtrado las etiquetas, eliminado los metadatos de los colaboradores y normalizado los identificadores y coordenadas. Las filas comienzan por tipo (nodo n, vía w, relación r) e identificador. Los nodos guardan incrementos enteros de longitud y latitud en diez millonésimas de grado respecto de (−3,73°, 40,30°). Las vías referencian nodos. Las relaciones contienen ternas de tipo, referencia y función. Si hay etiquetas, cierran la fila.

El método `encode` de [centro.py](../../centro.py) deriva la tabla de los elementos del extracto filtrado. El test exige correspondencia en ambos sentidos y coincidencia con el SHA-256 canónico antes de usarla. Para preparar únicamente la capa vectorial en una carpeta nueva se ejecuta `python -m Tests.centro --work .world/prueba`. El comando `python -m Tools.AssetManagement fetch --work .world/prueba` comprueba la capa y completa las demás entradas mediante sus proveedores.
