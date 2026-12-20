# Arquitectura del proyecto

El origen de verdad espacial son las entradas fijadas de cada región y sus correcciones explícitas. La escena representa una vista regenerable. El visor y el futuro proyecto de Unreal consumen la misma geometría.

```mermaid
flowchart TD
  A[Manifiestos y región] --> B[Adquisición y SHA-256]
  B --> C[OSM en metros locales]
  B --> D[MDT05 de IGN]
  C --> E[Entidades y grafos]
  E --> F[Celdas y dependencias]
  D --> F
  G[Recetas y referencias] --> F
  F --> H[GLB y materiales]
  F --> I[Mapas y campo de paso]
  H --> J[Blender y validador]
  H --> K[Visor local]
  I --> K
  H --> R[Plan de celdas y puntos de apoyo]
  R -.-> L[Importación UE]
  E --> M[Base derivada ODbL]
  M --> N[Paquete técnico]
  K --> N
  J --> N
  O[Catastro opcional] --> P[Contraste local]
  E --> P
  P --> Q[Estudio privado]
```

## Componentes y contratos

| Entrada | Responsable | Salida, vida útil y validación |
|---|---|---|
| `WorldData/regions`, `WorldData/manifests` | `core.py`, `acquire.py` | `.world/sources/<región>` reemplazable desde una fuente con el mismo hash. Un candidato nuevo se revisa aparte |
| OSM y GeoTIFF | `geo.py`, `height.py`, `network.py`, `report.py` | Entidades métricas con ID de objeto OSM, mapas de altura, grafos dirigidos y cobertura. Los JSON con coordenadas locales tienen contrato propio y no son GeoJSON WGS84 |
| Plantas y huellas | `cadastre.py` | Estadística independiente y variante opcional en `.world/private`. Prohibida en el material técnico público |
| Recetas, grafo y relieve | `ground.py`, `buildings.py`, `street.py`, `landmarks.py`, `materials.py` | Lotes de suelo, edificios y detalle, anclados al terreno. El punto interior asigna cada huella a una sola celda |
| Mallas y materiales | `mesh.py`, `glb.py`, `generate.py` | GLB 2.0 y manifiesto de hashes. Validar orientación, normales, índices y estadísticas. Celdas intermedias NPZ sin pickle, con suma separada |
| Huellas, adornos y rasante | `walk.py`, `Viewer/src` | Campo binario sin signo de 8 bits, 2.000 × 2.000, filas de norte a sur. 0 bloquea. Costes 1, 2, 3 y 5. Terreno en centímetros. El mapa y la cámara comparten coordenadas |
| Arte y etiquetas | `Assets/Original`, `WorldData/references` | ID de modelo separado de ID de fuente, referencias y cámara. Nunca sobrescribir con salidas |
| Escena verificada | `Tools/Blender`, `Viewer` | Vistas de control con cámara estable y documento autocontenido. Inspección en UE, cooking y ejecución constituyen puertas adicionales |

El contrato completo de coordenadas y manejo de caché figura en [PILOT](../Mapping/PILOT.md). Los usuarios de GLB deben conservar COLOR_0, UV, texturas, índices y normales. El consumidor comprueba los hashes antes de abrir. Los límites de celda son de generación. La futura decisión de tamaño de streaming depende de mediciones.

## Intercambio con el editor

El [lote de Getafe Centro](../../Tools/Unreal/README.md) deriva de la exportación técnica íntegra. Reúne por nombre estable las capas del GLB y los costes de paso de cada celda. El plan identifica la posición en centímetros de los pivotes y los pies, separa alturas de malla y MDT y conserva los hashes. El comprobador de Blender vuelve a colocar las mallas y contrasta polígonos, posiciones, UV y colores con la escena original. Los archivos de intercambio quedan fuera de Git y del contenido manual.

## Evolución prevista del motor

La importación solo escribe bajo una raíz de contenido generado. Separar módulos de Editor y runtime. Preferir malla estática por celda y capa, con anclaje en unidades de Unreal y material compartido por receta. Registrar colisión, punto de aparición, luz y actores deterministas. En una segunda importación comparar inventario y conteos. Un nivel diseñado y sus interiores tienen otra ruta y prioridad sobre el generado. Mantener el grafo y los identificadores disponibles para el GPS sin red.

Movimiento y cámara pertenecen al personaje. Simulación y navegación son servicios del mundo. Datos de misión, calendario y tráfico dependen de IDs persistentes. Un cambio de ID en OSM exige revisar un mapa de equivalencias. Guardar región, versión, transformación, último punto seguro y progreso de misión independiente de los nombres de malla. Al migrar, comprobar posición libre, buscar un punto válido próximo y, si falla, ofrecer el punto seguro sin perder el progreso recuperable.

El visor actual usa el esquema local `getafe-centro.paseo.1` y valida coordenadas, posiciones y orden de las postales. Un futuro guardado Win64 tendrá su contrato y pruebas de migración propios.

## Publicación y calidad

Una entrega técnica agrupa salidas verificables, datos públicos y procedencia, sin cachés internas. La instalación posterior del juego deberá comprobar ID de versión, plataforma, versión de motor y dependencias por chunk. El manifiesto de región no sustituye al manifiesto de un paquete cocinado. Los datos se preparan en directorios temporales, se validan y solo después se promueven. Toda medida de rendimiento debe citar entorno, configuración, duración, ruta, versión y resultados sin descartar los fallos.

Ver [ADR](../ADR/README.md), [investigación](../Research/README.md), [seguridad](../../SECURITY.md) y [política de distribución](../Licensing/README.md).
