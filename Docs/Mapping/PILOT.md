# Getafe Centro en metros

La región de ensayo cubre una ventana de 1.000 × 1.000 m centrada en E 437800, N 4462000 de ETRS89 / UTM 30N (EPSG:25830). Se extiende de (437300, 4461500) a (438300, 4462500). Es un recorte técnico que cruza límites de barrios. La denominación «Centro» identifica el piloto y no certifica una delimitación administrativa.

## Reconstrucción

Se requiere Python 3.12 de 64 bits. Desde la raíz, después de activar un entorno virtual vacío, ejecute lo siguiente.

```bash
python -m pip install --only-binary=:all: --require-hashes -r WorldBuilder/requirements.txt
python -m WorldBuilder download --region getafe-centro
python -m WorldBuilder validate
python -m WorldBuilder process
python -m WorldBuilder generate
python -m WorldBuilder verify
python -m WorldBuilder report
```

El directorio por defecto es `.world/`. Puede cambiarlo con `--work` detrás de cada subcomando. Solo `download` y la comparación catastral opcional usan la red. `generate` incluye la exportación, también se acepta `export`. La primera ejecución necesita unos cientos de MB libres. Para validación adicional use Node 24, npm y Blender con el importador glTF disponible.

```bash
npm ci --prefix Viewer --ignore-scripts --no-audit --no-fund
npm run validate --prefix Viewer
blender -b -t 2 -noaudio -Y --python-exit-code 1 -P Tools/Blender/inspect_scene.py -- .world/output/getafe-centro/scene.glb --out .world/renders --views plaza casa-consistorial magdalena
```

El verificador comprueba todos los archivos declarados, el manifiesto, la estructura de los buffers glTF, los índices, la finitud de coordenadas, las normales y el sentido de los triángulos. La prueba independiente con Blender verifica el número de mallas y polígonos y puede producir renders. Los renders son inspecciones de la malla. El editor de Unreal requiere su propia validación.

## Contrato de coordenadas

La capa geográfica entra en longitud, latitud (WGS 84, orden XY explícito). PROJ convierte a EPSG:25830 antes de toda distancia, área y recorte. El origen fijo (437800, 4462000, 625) permite incorporar celdas adyacentes. La Z de entrada es altitud ortométrica en metros, sin tratarla como altura elipsoidal.

| Espacio | X | Y | Z |
|---|---|---|---|
| Local, metros | E − 437800 | N − 4462000 | H − 625 |
| glTF, metros | este local | arriba local | −norte local |
| Unreal, centímetros | norte local × 100 | este local × 100 | arriba local × 100 |

Al transformar a un sistema de otra quiralidad también hay que revisar el orden de vértices. Referencia de proyección para (−3.7326, 40.3054) en metros UTM (437744.685, 4461911.992). El test de ida y vuelta controla la aritmética. No mide la exactitud física del levantamiento ni la deriva entre épocas WGS 84 y ETRS89.

## Fuentes, instantánea y actualización

El [manifiesto](../../WorldData/manifests/getafe-centro.lock.json) fija las consultas, fecha solicitada, hashes y atribuciones. La consulta de [Overpass](https://overpass-api.de/) incluye 100 m de margen, vías completas, miembros de multipolígonos y objetos urbanos. Se usan solicitudes puntuales de preparación conforme a las [pautas de la instancia](https://dev.overpass-api.de/overpass-doc/en/preface/commons.html). Se excluyen metadatos de colaboradores, contactos y etiquetas innecesarias. La respuesta se ordena y serializa de forma canónica antes de fijar su hash. El reloj global del servidor cambia entre consultas históricas. El hash original identifica solo la descarga inicial. A escala municipal conviene un extracto propio como [BBBike Madrid](https://download.bbbike.org/osm/bbbike/Madrid/) en caché, con otro adaptador y control de límites. Nunca utilizar el API de edición como backend del juego.

El [WCS del IGN](https://servicios.idee.es/wcs-inspire/mdt?service=WCS&request=GetCapabilities) identifica el MDT05 procedente de PNOA-LiDAR. Se solicitan 20 m de margen y GeoTIFF en el propio huso ETRS89. Se verifican el paso de 5 m, el origen, PixelIsArea y la ausencia de huecos o alturas imposibles. El centro de cada píxel se muestrea con interpolación bilineal. Los nodos de terreno se vuelcan de norte a sur en centímetros relativos con paso de 5 m. No se conoce la fecha exacta de vuelo de esta tesela. El rango de campaña procede de la [tabla del SCNE](https://www.scne.es/tablaProductos.php).

- © OpenStreetMap contributors. Datos ODbL 1.0, [atribución](https://www.openstreetmap.org/copyright).
- Obra derivada de MDT05-cob1 2008-2015 CC-BY 4.0 [scne.es](https://www.scne.es/productos.html). La malla modifica muestreo, recorte y origen.
- La ficha de [Catastro](../../WorldData/manifests/getafe-centro.cadastre.json) documenta la descarga independiente opcional. Dirección General del Catastro (Ministerio de Hacienda), autora y propietaria de la información. Los datos se contrastan localmente.

Para equipos desconectados, copie `osm.json` y `mdt.tif` de una caché validada y ejecute `python -m WorldBuilder download --offline --sources RUTA`. Un fallo de hash interrumpe el proceso. Para estudiar una edición nueva use `download --candidate`, revise cambios y licencias en `.world/candidates/getafe-centro/`, promueva el nuevo manifiesto en una PR y use una caché independiente. Nunca eluda la comprobación de hashes.

## Alturas y geometrías

Se reconstruyen los exteriores e interiores de multipolígonos, se reparan geometrías inválidas y se filtran degenerados. El proceso descarta duplicados geométricos exactos, recorta al rectángulo y marca las huellas parciales. Se asigna cada edificio completo a la celda de su punto interior. Las partes sustituyen el área correspondiente del volumen base. El detalle se extiende ligeramente fuera de la región en balcones y vegetación. Una futura unión de regiones requiere reconciliar las huellas recortadas en sus bordes.

Por orden de preferencia se aplican modelos específicos, altura etiquetada en metros, plantas × 3 m + 0,65 m de remate y altura de cubierta si consta, y una estimación determinista por tipología y semilla. El anclaje es una muestra del terreno. La coronación se nivela y la cimentación se prolonga bajo la rasante. Las anchuras de vías siguen ancho explícito, número de carriles por anchura típica o perfil de vía. La acera genérica de 1,6 m, farolas, comercios ficticios, tejados y balcones son aproximaciones. El grafo conserva nodos compartidos y respeta las direcciones básicas. No resuelve todos los accesos, cruces peatonales, restricciones de giro ni rasantes de puentes y túneles.

## Comparar sin distribuir originales

```bash
python -m WorldBuilder compare
python -m WorldBuilder generate --study
python -m WorldBuilder verify --folder .world/private/models/getafe-centro
```

Se puede sustituir la descarga por `compare --zip RUTA --offline`. El analizador abre en streaming solo `buildingpart.gml` del ZIP con SHA-256 fijado. Conserva polígonos sobre rasante e ignora direcciones, propietarios y referencias catastrales. Mide área común respecto de cada huella y agrupa por plantas. Con al menos 70 % de solape, la variante de estudio utiliza el número de plantas con más superficie en las huellas que carecen de mejor estimación y de receta específica. El recuento de plantas no equivale a una cota. Las cubiertas, fachadas y materiales proceden de reglas propias. No se sustituye la planta de OSM por la cartografía catastral.

El muestreo de agosto de 2026 contiene 5.813 partes sobre rasante en el recorte. 1.416 de 1.511 huellas cumplen el umbral. La mediana de cobertura es 92 %. Entre las 146 con niveles OSM, 101 coinciden con la moda superficial. La diferencia absoluta media es 0,418 plantas. OSM puede incorporar datos del propio Catastro. La concordancia no certifica exactitud independiente. En alpha.3 se respetan cinco recetas propias, incluida la estación, cuya ficha OSM ya aportaba una altura. En la variante privada hay 1.249 alturas aproximadas por plantas catastrales, 146 por niveles de OSM y 111 por tipología, además de esos cinco exteriores. En la región distribuible se usan las cinco recetas, 146 niveles de OSM y 1.360 estimaciones tipológicas. La variante local y la tabla de correspondencias quedan excluidas de la entrega pública.

## Incrementalidad

Cada celda de 100 m depende del código geométrico, las recetas, configuración, relieve y entidades próximas. Para edificios asignados se incluye su entorno viario aunque la huella supere el límite. El cambio de MDT o código invalida todas las celdas. La rotulación de los ocho bajos ficticios se define en [comercios.json](../../Assets/Original/comercios.json). Un cambio de texto o color en ese catálogo renueva la textura del GLB y el hash de exportación sin cambiar los vértices de las celdas. Actualizar también su SHA revisado en Assets/Manifests. Se comprueba cada caché NPZ por SHA-256, sin pickle, y se reconstruye si falla. La fusión final en GLB se repite siempre. `generate --cell e437800_n4461900` permite aislar una celda. La ficha de cobertura sigue describiendo la región, mientras la sección de malla mide solo lo exportado. `--rebuild` ignora la caché. Los modelos manuales se mantienen fuera del árbol generado, en [recetas](../../Assets/Original/getafe-centro.json), y se detiene la generación si desaparece su anclaje.
