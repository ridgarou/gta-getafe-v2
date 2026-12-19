# Especificación de GTA Getafe V2

Esta es la especificación consolidada de producto e ingeniería. **R** indica un requisito de partida. **D** identifica una decisión adoptada. **P** indica una propuesta que precisa evaluación. **F** describe un requisito futuro que sigue en alcance. Los estados de entrega, evidencias y bloqueos se mantienen en el [estado del proyecto](Docs/Development/PROJECT_STATUS.md), los [objetivos verificables](GOALS.md) y el [roadmap](ROADMAP.md).

## 1. Producto y prioridades

**R01.** Desarrollar un mundo abierto original de Getafe, Madrid, para Windows x64, jugable sin conexión tras la instalación, con español principal y recursos localizables a inglés y otros idiomas. Valorar Linux más adelante. Mantener el municipio real a escala 1:1, con lugares reconocibles, libertad de exploración a pie y en vehículo, gente, trabajos y misiones. GTA V y VI orientan las expectativas de libertad, densidad y calidad. Arte, marcas de ficción, diálogos, personajes, música, código y narrativa serán originales o estarán autorizados. El nombre del repositorio es provisional para uso de desarrollo.

**R02.** En conflictos prima la legalidad y la seguridad, después evitar costes, preservar el trabajo existente, funcionamiento efectivo, fidelidad geográfica, automatización municipal, mantenibilidad, identidad visual, continuidad entre sesiones, rendimiento, simulación, extensión y finalmente variedad de juego. Validar un recorrido pequeño de principio a fin antes de ampliar superficie. Evitar requisitos innecesarios de nube o hardware de gama alta.

## 2. Reconstrucción territorial

**R03.** Cubrir todo el término municipal por regiones con origen estable y transformaciones reversibles. Verificar límites y nombres oficiales antes de afirmar cobertura administrativa. Además de los barrios de la [matriz territorial](Docs/Development/PROJECT_STATUS.md), abarcar el Cerro de los Ángeles, polígonos Los Ángeles, San Marcos y El Lomo, zonas comerciales y empresariales, campo, Manzanares, ferrocarril y accesos. La lista se amplía con los límites oficiales.

**R04.** Respetar ejes y anchos, calzadas, número y sentido de carriles, aceras, carriles bici, cruces, pasos de peatones, rotondas, semáforos, túneles, puentes, vías férreas, aparcamientos y plazas. Conservar topografía, parcelas autorizadas, orientación y contornos, alturas y plantas, patios, desniveles, zonas verdes, cauces, caminos rurales, vegetación, mobiliario y señalización española. No sustituir datos comprobados por heurísticas arbitrarias. Probar escala, orientación, unidades e ida y vuelta.

**D01.** Piloto `getafe-centro` de 1.000 × 1.000 m, en 100 celdas de 100 m. Sistema ETRS89 / UTM 30N EPSG:25830, origen E 437800, N 4462000, H 625 m. Dominio en metros este, norte, arriba. glTF en este, arriba, sur. Unreal en centímetros norte, este, arriba. [Contrato y reconstrucción](Docs/Mapping/PILOT.md).

**R05.** Consultar OSM, IGN, CNIG, MDT y MDS, PNOA, nubes LiDAR y ortofotos, Catastro INSPIRE, callejeros del Ayuntamiento, Comunidad de Madrid, datos.gob.es, movilidad y transporte. Preferir fuentes primarias con permisos adecuados. Registrar URL, fecha de consulta y vigencia, licencia, resolución, cobertura, CRS, calidad, límites, transformaciones, redistribución, atribución y hashes. Resolver discrepancias por procedencia y fecha, sin promediar observaciones incompatibles. Separar capas y estudiar obligaciones antes de combinarlas.

**D02.** Consultas puntuales históricas de OSM y MDT05 por WCS. Catastro aporta contraste local de plantas para generar volúmenes propios sin copiar los ficheros originales. La variante de estudio y los cruces individualizados quedan aislados. **P01.** Para el municipio, extracto regional y adaptador PBF, medidas LiDAR de cubierta menos terreno con percentiles robustos e incertidumbre, contraste con observaciones públicas y aprobación de licencias por capa.

## 3. Identidad arquitectónica

**R06.** Catalogar identificador estable, nombre, categoría, dimensiones, coordenadas, geometría, origen, modelo, referencias, confianza, nivel visual y estado de cada hito. Priorizar plaza de la Constitución, Ayuntamiento, calle Madrid, catedral de Santa María Magdalena, Hospitalillo, teatro Federico García Lorca. Ampliar a Hospital Universitario, Coliseum, Cerro de los Ángeles, Universidad Carlos III, Getafe Central, Cercanías y MetroSur, Getafe 3, Bulevar, centros deportivos y culturales, bibliotecas, parques, plazas, monumentos, edificios históricos y comercios característicos. Limitar infraestructuras sensibles a exteriores públicos apropiados. Usar espacios ficticios para interiores restringidos y actividades narrativas sensibles.

| Nivel | Tratamiento objetivo | Evidencia |
|---|---|---|
| A | Hito modelado específicamente, escala, cubierta, vanos, materiales y ornamentación distintivos | Fuentes contrastadas, cámaras comparables y diferencias revisadas |
| B | Eje o bajo destacado con módulos y variaciones propias | Esquina, portales y relación con los colindantes contrastados |
| C | Huella, altura, tipología y materiales representativos | Procedencia o estimación marcada y repetible |
| D | Elemento secundario, instancia o silueta distante | LOD, HLOD y coste comprobados |

**R07.** Buscar varias perspectivas en Commons, Mapillary, KartaView, Flickr, fuentes municipales, archivos públicos, medios locales y establecimientos cuando sus permisos lo permitan. Estudiar proporciones, materiales, colores, fachadas y cubiertas, ventanas, balcones, portales, escaparates, toldos, rótulos, pavimentos, marquesinas, farolas y arbolado. Generar mallas y texturas originales utilizables en Unreal. Fotogrametría, texturizado o entrenamiento requieren derechos específicos. Distinguir observación y reutilización. No extraer de Google Maps o Street View imágenes ni datos para la reconstrucción.

**D03.** Mantener [catálogo visual](WorldData/references/centro.json), [recetas](Assets/Original/getafe-centro.json) y [peticiones al propietario](Docs/Mapping/VISUAL_REFERENCE_REQUESTS.md). Ante un hueco real, pedir enseguida vistas útiles, agrupadas por cercanía, con ID, coordenadas de observación, enlace, ángulo, detalle, motivo, prioridad, Goal, issue y recurso. Verificar autoría, permisos y privacidad. Admitir observaciones originales. No publicar archivos personales por defecto. Continuar con aproximaciones identificadas y otros sistemas mientras llegan. Relacionar recepción, validación, cambio de modelo, generación selectiva, colisión, LOD y comparación antes/después. Conservar la mejora al regenerar. El nivel alcanzado se evalúa aparte del pretendido.

**R08.** Catálogo de locales separado del código y actualizable. Bares, restaurantes, cafeterías, supermercados, centros comerciales, gasolineras, talleres, farmacias, pequeños negocios y establecimientos emblemáticos. Revisar identidad, marcas, derechos y cambios de ocupación. Si faltan permisos usar diseños ficticios inspirados en tipologías locales. Nunca asociar ficticiamente a personas o negocios reales con delitos o daños reputacionales.

**R09.** Informar por región y barrio sobre procedencia, cobertura de calles, edificios, locales y POI, desviaciones de posición y contorno, altura, proporción de hitos propios y porcentaje de fachadas verificadas. Distinguir verificado, fuente única, estimación, generación procedural y ficción. Incluir denominador y límites de cada métrica. Comparar desde cámaras equivalentes fotografía enlazada, modelo anterior y revisado, render, resultado del visor y captura en motor cuando exista. Priorizar discrepancias. No atribuir una imagen conceptual al motor.

## 4. Getafe World Builder

**R10.** Subsistema ETL independiente del motor, por línea de comandos, con adquisiciones versionadas y reanudables, caché y entradas locales verificables, respeto de cuotas de proveedores, salidas estructuradas y códigos de error. Una región registra ID, límites, coordenadas, origen, fuente, versión, semilla, generador, dependencias, recursos, hashes, estado de generación y validación y fecha. Configurar otro municipio sin reescribir el núcleo.

**D04.** Python 3.12, NumPy, Shapely, pyproj, tifffile y Pillow. Subcomandos `download`, `validate`, `process`, `generate` o `export`, `report`, `verify` y `compare`. Conservar metadatos en Git y descargas fuera. Normalizar, reparar, deduplicar, separar vías por uso, mantener patios, nodos y partes, estimar alturas con precedencia documentada y medir conectividad. Generar por celda, con entradas cercanas y prioridad de recetas personalizadas sobre procedimientos. Una referencia manual perdida debe causar un diagnóstico. Blender y el validador de Khronos revisan el GLB.

**F01.** Completar reglas para usos residenciales, industriales y comerciales, terreno, mapas de altura, edificios, fachadas, cubiertas, vías, aceras, splines, cruces, rotondas, carriles, señalización, pasos de peatones, semáforos, aparcamientos, vegetación, navegación y puntos de aparición de personas y vehículos. Generar grafos, capas de World Partition, materiales, referencias e informes. Automatizar importación configurable, determinista, incremental, repetible e idempotente por calle, celda, región y municipio. Evitar duplicados, costuras y pérdida de trabajo manual. Versionar compatibilidad de contenido y partidas.

## 5. Motor y herramientas

**R11.** UE5 estable compatible, C++ para sistemas, Blueprints cuando faciliten iteración. Comprobar soporte, licencia y coste antes de incorporar World Partition, One File Per Actor, Nanite, Lumen, HLOD, PCG, Chaos Physics y Vehicles, Mass Entity, ZoneGraph, StateTree, Enhanced Input, Gameplay Tags y Unreal Automation Framework. Preferir alternativas estables a experimentales. Nunca incluir el motor ni contenido restringido en Git.

**P02.** Evaluar C# y .NET LTS para orquestación, validación e instalación. Python, Blender sin interfaz, Blender Python, Geometry Nodes, GDAL, PROJ, QGIS, GeoPandas, Shapely y PDAL para GIS y modelado. Elegir GeoJSON, GeoPackage, GeoTIFF, GLB o USD por caso. Docker solo si mejora la reproducción. Evaluar City Sample y sus vehículos, edificios y multitudes, Lyra, Cesium, Fab, OpenGameArt, Poly Haven, ambientCG, Kenney y proyectos abiertos de tráfico y generación urbana. Distinguir descarga gratuita, redistribución y uso dentro del paquete cocinado.

**D05.** Un visor WebGL 2 autocontenido comprueba la misma escena, mapa y navegación. Permite ensayar la [ruta](Docs/Gameplay/PASEO.md) antes de disponer de UE. La primera entrega de juego requiere su propia validación en Windows.

## 6. Sistemas de juego en alcance

**F02.** Personaje original, cámara en tercera y opcional en primera persona, movimiento, carrera, salto, agachado, animación, objetos, salud, inventario, personalización y transiciones de vehículo. HUD, minimapa y mapa completo desde el mismo modelo espacial, calles y barrios reales, marcadores, GPS, menú principal y pausa, ajustes de controles y gráficos, inventario y misiones. Guardado versionado, migraciones razonables y recuperación segura si cambian regiones. Documentar incompatibilidades.

**F03.** Turismos, motocicletas, furgonetas, camiones, autobuses y bicicletas originales habituales en España. Conducción accesible, física, cámaras, colisiones, daños, frenado, reversa, luces, claxon, aparcamiento, sonido y NPC conductores. Tráfico por la derecha y de acuerdo con sentidos, carriles, prioridades, semáforos, límites, glorietas, pasos, incorporaciones y estacionamiento reales. Evitación de colisiones, densidades y estilos de conducción variables.

**F04.** Población ficticia dinámica por zona y hora. Aceras, cruces, rutinas diarias, conversaciones ambientales, reacciones al jugador, visitas a locales y varios comportamientos. Luz solar y urbana, día y noche, tiempo meteorológico, lluvia, niebla, viento, audio, tráfico y horarios simulados. Estudiar clima y naturaleza locales. Variar precisión de simulación por distancia.

**F05.** Interiores progresivos, originales o autorizados, de viviendas ficticias, bares, restaurantes, tiendas, garajes, talleres, oficinas y centros comerciales. Investigar generación procedural y carga bajo demanda. No se precisa replicar cada interior real.

**F06.** Exploración libre, misiones principales y secundarias desacopladas mediante datos, trabajos, mercancías, taxi, carreras, economía, adquisición de vehículos y propiedades, inventario, relaciones, eventos dinámicos, ocio, reputación, policía y persecuciones ficticias. Personajes, organizaciones, localizaciones sensibles y tramas delictivas de ficción. Estado persistente, abandonos y recuperación de misiones.

## 7. Ingeniería, publicación y continuidad

**R12.** GitHub público, cuenta Free ordinaria, coste objetivo de 0 €, sin Student, Pro, créditos temporales ni servicios de pago. Usar el complemento de GitHub, Git, CLI o API oficial como apoyo. Prohibido cambiar visibilidad, titular o nombre, contratar, aceptar licencias personales, instalar en equipos ajenos o crear infraestructura auxiliar sin autorización. Mantener ramas y PR verificadas, issues agrupadas, hitos por versión y dependencias corregibles. Asegurar la [continuidad](AGENTS.md) con checkpoints pequeños, sin asumir reanudación automática.

**R13.** Git para fuentes pequeñas, scripts, configuraciones, metadatos, esquemas, pruebas y documentación. LFS solo si hay una necesidad justificada y cuota segura. Excluir datasets masivos, productos, cachés, secretos y recursos restringidos. Asset Manager controla identidad, versión, procedencia, licencia, checksum, adquisición, instalación, validación, compatibilidad y dependencias. Clasificar como original, redistribuible, solo juego compilado, descarga individual, cuenta o aceptación y no utilizable. Sin eludir consentimientos. Licencia definitiva propia pendiente de autorización. Preservar por separado ODbL, atribuciones, bases derivadas y avisos.

**R14.** Automatizar validaciones, seguridad, recursos, generación, pruebas, compilación y publicación según viabilidad técnica real. Runners estándar, credenciales mínimas, dependencias fijadas, retención y consumo revisados, sin secretos en código no confiable. Reducir cachés y artefactos. Para UE pesado, alternativa privada aislada solo con autorización. No conectar runners propios persistentes a este repositorio público. Ver [infraestructura](Docs/Infrastructure/README.md).

**R15.** Versionado semántico y GitHub Releases. Base portable y paquetes compatibles de mapas, texturas HD, vehículos y contenido. Estudiar Primary Asset Labels, chunks, Pak e IoStore. Actualizador que consulta solo el origen oficial, comprueba versión e integridad, reanuda, evita descargas idénticas y recupera una instalación interrumpida. Dividir antes de los límites del proveedor. Distribuir solo lo autorizado. Cada entrega identifica commit, versión y herramientas, región, contenido y requisitos, controles, pruebas, créditos, instalación, problemas, changelog, manifiesto y SHA-256. Validar los archivos publicados.

**R16.** Una entrega técnica requiere adquisición real repetible, datos procesados, geometría verificable preparada para UE e informe de calidad. La entrega jugable además exige compilación, cooking, empaquetado con ficheros necesarios, instalación limpia, integridad, arranque, carga, movimiento, comprobación de funciones anunciadas y revisión de derechos. Identificar hardware, versión del motor, logs, capturas reales o limitaciones. Mantener separados los estados pendiente, investigación, diseñado, implementado, compilado, probado, validado, publicado y bloqueado.

**R17.** Probar GIS, topología, escalas, generación e importación, streaming, regiones, movimiento, vehículos, tráfico, NPC, misiones, persistencia, compilación, instalación modular y compatibilidad. Medir cobertura y tiempos de generación, tamaños, FPS y tiempos de cuadro, RAM, VRAM, CPU, GPU, inicio y carga de zonas, entidades y vehículos. Objetivo orientativo de 60 FPS a 1080p en gama media con perfil adecuado. Requiere hardware identificado y mediciones antes y después. Perfiles bajo, medio, alto, ultra y personalizado. Escalado de resolución, streaming de mundo y texturas, HLOD, instancias, materiales compartidos, culling, simulación distante simplificada y carga de interiores bajo demanda.
