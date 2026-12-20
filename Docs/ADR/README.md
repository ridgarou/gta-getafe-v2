# Registro de decisiones arquitectónicas

Cada entrada registra problema, decisión, alternativa y consecuencias. Para cambiar una decisión, añadir una entrada posterior indicando cuál sustituye. Fecha base de este registro, 19 de diciembre de 2026.

## ADR-001 · Aceptada · Dominio GIS fuera del motor

Para reconstruir y probar un municipio en equipos sin Unreal, usar Python 3.12, GEOS vía Shapely, PROJ y matrices. Mantener JSON local, GeoTIFF y GLB verificables por herramientas independientes. Se evaluaron procesarlo todo en el editor, una primera herramienta en C# y una base PostGIS. El primer recorte cabe en memoria. Este enfoque evita instalar el motor o un servicio para ejecutar GIS y obliga a validar el intercambio explícitamente. Reconsiderar PBF y GeoPackage al crecer.

## ADR-002 · Aceptada · Escala y anclaje

Una proyección en grados introduciría distintas escalas por eje. Un sistema de coordenadas geocéntrico y teselas remotas añade complejidad al piloto offline. Usar origen fijo en EPSG:25830 y coordenadas locales en metros. Las transformaciones glTF y UE están en [PILOT](../Mapping/PILOT.md). Los ensayos de ida y vuelta cuantifican error numérico. Verificar de nuevo orientación y escala dentro del editor.

## ADR-003 · Aceptada · Aislar el estudio de alturas

La necesidad de mejorar alturas no justifica mezclar indiscriminadamente bases con distintas obligaciones. Adoptar una rama pública reproducible OSM y MDT05 por capas, y otra de contraste con Catastro que solo vive en disco local. Una unión permanente por referencia parcelaria se descarta para esta versión. Los productos de estudio requieren otra revisión antes de su distribución. La base ODbL sigue accesible y la capa de elevación mantiene sus propios créditos.

## ADR-004 · Aceptada · Recetas y celdas

Un modelo monolítico manual sería difícil de actualizar. Aplicar recetas específicas por ID antes de la tipología genérica, mantener una semilla y dependencias por celda de 100 m. Conservar cachés intermedias verificables y fusionar GLB completo para revisión. El coste de empaquetar el GLB persiste en regeneraciones parciales. Un cambio global de código o relieve se invalida de manera conservadora. Probar bordes al unir regiones.

## ADR-005 · Aceptada · Verificación sin GPU dedicada

La construcción de un juego para Windows depende de herramientas distintas de las del generador. Usar Khronos, Blender y un visor local WebGL con el mismo GLB, navegación y cinco paradas. Permite revisar resultados y regresiones sin publicar un paquete de motor sin ensayar. El visor consume memoria al descomprimir y carece de física tridimensional completa. Conservar pruebas independientes del motor.

## ADR-006 · Aceptada · Integración pública con gasto acotado

Ramas feature/fix, integración en develop y PR de entrega a main. Validaciones ligeras para cada PR y piloto completo antes de integrar cambios de mundo en main. No almacenar binarios regenerables en Git ni exigir LFS. No ejecutar una PR pública en un runner persistente propio. Las [cuotas](../Infrastructure/README.md) exigen controlar almacenamiento, dependencias y retención. La configuración de reglas de rama depende de permisos administrativos efectivos.

## ADR-007 · Seleccionada para validación · UE 5.9 y Windows x64

El punto de partida es la versión estable 5.9 de Epic. Se ha evaluado 5.8 como alternativa y se han anotado [herramientas y restricciones](../Research/README.md). Usar C++ para el módulo reproducible, separar Editor, runtime y datos. Evitar API experimental como dependencia única del juego. La decisión de versión queda sujeta a compilar, importar dos veces y ejecutar una ruta con SDK y hardware concretos. Separar mapas y arte manual de cualquier ruta regenerable.

## ADR-008 · Aceptada · Recuperación verificable

Una conversación puede agotarse mientras siguen ejecutándose acciones externas. Mantener el contrato de producto en PROJECT_SPEC, objetivos en GOALS, cronología CP en PROJECT_STATUS y el siguiente paso en NEXT_STEPS. Contrastar el inventario en vez de copiar estados antiguos. Los hashes, SHA y enlaces inmutables hacen posible evitar trabajo duplicado. El registro del repositorio y el Goal del hilo son independientes.

## ADR-009 · Aceptada · Comparaciones por versión

Mover la cámara con la fachada ocultaría un error de orientación. A partir de alpha.2, [las ocho vistas](../Mapping/FidelityReports/PORTADA.md) usan posiciones en metros independientes del modelo. Contrastar el GLB actual con la descarga de la versión anterior fijada por SHA-256. Mantener el mismo relieve, cámara, objetivo, iluminación y muestreo. Cotejar el recibo de cada imagen. La plataforma de render puede cambiar píxeles individuales y tiempos. Las sumas se publican por entrega.

La muestra histórica de alpha.1 se conserva. Los binarios nuevos se incluyen en Releases. La comparación funciona sin servidor, con archivos relativos en un ZIP. Sus controles verifican ambos GLB y sus vistas por separado de las pruebas de navegación del visor. Las sesiones de validación local con intercepción se identifican en los registros. Para publicar se exige además apertura directa desde disco en el runner estándar. No se distribuye Blender.
