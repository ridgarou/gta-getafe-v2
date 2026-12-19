# Estado verificable del proyecto

## CP-015 · 19 de diciembre de 2026, 22:41 UTC

G05.1 activo en [#18](https://github.com/ridgarou/gta-getafe-v2/pull/18). La [CI inicial](https://github.com/ridgarou/gta-getafe-v2/actions/runs/50548068987) pasó sobre [8e8b53b](https://github.com/ridgarou/gta-getafe-v2/commit/8e8b53b697e0ee4c6f4175f5bba05b072d49391d). Se añadió el [tramo peatonal y el encuentro con Leganés](../Mapping/FidelityReports/PORTADA.md) en `fix/portada-y-paseo`. Las tres VR tienen cambios comprobados en modelo. Se corrigieron un árbol que invadía un edificio y un escaparate elevado sobre la acera. La franja libre se comprueba sobre geometría vectorial y la continuidad del eje sobre la malla. Se mantienen los perfiles de la torre, el mirador y el portal hasta el límite de dibujo de edificios.

Khronos validó primero e437800_n4461900 y e437800_n4462000. El GLB intermedio `22df144073982b5e2b4d590dc9a5f7d93582c6cc1b53d006bbb84411dcb55355` tiene 913.634 triángulos, 298 mallas, 17 materiales y cero errores y avisos. Cinco etapas, 1.521,45 m. Solo ocho de los 100 ficheros de geometría de celda difieren de la caché original. La textura de comercios se comparte también fuera del tramo. Ocho cámaras inspeccionadas en Blender durante el desarrollo. Tras ordenar las importaciones, 85 pruebas Python, once de Node, Ruff y Prettier pasaron. Comprobar la CI del último SHA y preparar alpha.2 con sus propios comprobantes. Se está generando la serie de comparación de alpha.1 en `.world/alpha2/comparison/Antes`. Revisar `render.json` antes de reutilizarla. Continuar con `python Scripts/checkpoint.py --github --verify` y la [distribución](../../Tools/Packaging/README.md).

## CP-014 · 19 de diciembre de 2026, 22:29 UTC

G05.1 en `fix/portada-y-paseo`, a partir del [portal corregido](https://github.com/ridgarou/gta-getafe-v2/commit/2a69765). El [contraste de 2003](https://commons.wikimedia.org/wiki/File:Plaza_de_Getafe.jpg) complementa las vistas de 2002 y 2014. La plaza w93651763 recupera los dos jardines de OSM, el vaso cuadrado de la fuente en n12072162081 y los paseos diferenciados. El pórtico tiene paso de aproximación libre y cinco jardineras ajustadas al MDT. Posición de farolas, bancos y especies estimadas. Ver [VR-0003](../Mapping/VISUAL_REFERENCE_REQUESTS.md). No se incluyen imágenes externas en el proyecto.

Primero se validó e437700_n4461900. Durante la revisión, el GLB intermedio `bf76a31de48be0e88fce3ff0bf21ace86fbdc43f5b6bcf18a4d7eeefe1451a84` pasó Khronos y las cinco etapas, 1.523,24 m. Se inspeccionaron dos cámaras en Blender y se ajustó el adoquín de la plaza a los ejes. Pasaron 81 pruebas Python y 11 de Node. Siguiente control, `python -m WorldBuilder generate --work .world/alpha2 --cell e437800_n4461900` al alinear el canal de calle Madrid. Pendiente comprobar la región y el paquete final en Actions.

## CP-013 · 19 de diciembre de 2026, 22:22 UTC

G05.1 activo. [#17](https://github.com/ridgarou/gta-getafe-v2/pull/17) integrada tras [CI](https://github.com/ridgarou/gta-getafe-v2/actions/runs/50546328081) en [7744ff6](https://github.com/ridgarou/gta-getafe-v2/commit/7744ff6d492a1af396a599462d21988ef8476b29). En `fix/portada-y-paseo` se corrigió [VR-0001](../Mapping/VISUAL_REFERENCE_REQUESTS.md) sobre el segmento de 5,42 m del anillo exterior de r13844099. El umbral, la vista de la tercera parada y el frente de w405341898 se ajustan a la nueva esquina. El ala larga conserva el patio y queda libre del portal. Pendiente el contraste opcional de aspecto actual. Alpha.1 se conserva intacta.

Se verificó primero la celda e437900_n4461900 con 9.302 triángulos y luego la región en `.world/alpha2`. El GLB intermedio SHA-256 `0edbf6b3f17913086bf807d1935e0b44205ae7086b410d22bd8bd66756fd7b1b` tiene 887.363 triángulos. Cero errores y avisos en Khronos, cinco paradas y 1.524,03 m en la prueba de movimiento. Se comparó desde el frente y la esquina en Blender 5.2.6 LTS. Pasaron 79 pruebas de Python y 11 de Node, Ruff y Prettier. Para continuar, ejecutar `python -m unittest Tests.test_centro` y ajustar la plaza y calle Madrid antes de la galería definitiva. La distribución todavía apunta a la edición anterior.

## CP-012 · 19 de diciembre de 2026, 22:10 UTC

G05.1 reanudado en el hilo con el mismo contrato. Fase 1 publicada y en revisión tras recibir comentarios sobre las fachadas. Único árbol en `feature/cierre-piloto` sobre [70d1f8a](https://github.com/ridgarou/gta-getafe-v2/commit/70d1f8aef4e0dffce7e0024d0014bd2e33a399b5). Al recuperar la sesión se conservaron los cambios de `Scripts/checkpoint.py`, dos ficheros de pruebas y el [registro de la entrega](LAST_TECHNICAL_RELEASE.json). Ninguna generación seguía activa.

- [#15](https://github.com/ridgarou/gta-getafe-v2/pull/15) entró en develop y [#13](https://github.com/ridgarou/gta-getafe-v2/pull/13) en main. Pasaron [CI](https://github.com/ridgarou/gta-getafe-v2/actions/runs/50517165454), [dependencias](https://github.com/ridgarou/gta-getafe-v2/actions/runs/50517165538), [piloto](https://github.com/ridgarou/gta-getafe-v2/actions/runs/50517165561) y [CI de main](https://github.com/ridgarou/gta-getafe-v2/actions/runs/50517331573). [Preparación](https://github.com/ridgarou/gta-getafe-v2/actions/runs/50517397861) y [descarga e instalación públicas](https://github.com/ridgarou/gta-getafe-v2/actions/runs/50517920302) correctas. [v0.1.0-alpha.1](https://github.com/ridgarou/gta-getafe-v2/releases/tag/v0.1.0-alpha.1) se publicó el 19 de diciembre a las 17:33 UTC. Sus 12 adjuntos suman 73.977.487 bytes. SHA-256 de `manifest.json` · `0002be7e899f8c43db1d06011b29915aef80e2e3dea0b5d8ea3d5eff185cc650`.
- Tras descargar por separado el borrador y la versión pública se comprobaron sumas, doble instalación, restauración de fuentes, igualdad binaria del GLB y HTML de CP-005 y las cinco etapas del controlador (1.523,80 m). Chromium 158 abrió el fichero desde disco sin red en el runner. La [galería](../Mapping/FidelityReports/Centro/README.md) conserva 22 imágenes. Ninguna prueba de motor ni de Windows. `python Scripts/checkpoint.py --github --verify` contrastó la etiqueta, los adjuntos, la copia local, dos entradas y diez salidas. Las 19 pruebas de recuperación y distribución pasaron tras añadir el contraste del recuento de pendientes.
- [Hito 1](https://github.com/ridgarou/gta-getafe-v2/milestone/1) y [#1](https://github.com/ridgarou/gta-getafe-v2/issues/1), [#2](https://github.com/ridgarou/gta-getafe-v2/issues/2) y [#3](https://github.com/ridgarou/gta-getafe-v2/issues/3) cerrados. Su contador agregado todavía indicaba tres abiertas. La consulta individual y el filtro de pendientes del hito devolvieron cero. Siguen abiertas #4–7. [Dependabot para pip](https://github.com/ridgarou/gta-getafe-v2/actions/runs/50517337878) falló al importar mesonpy durante la resolución de otras versiones. La propuesta [#16](https://github.com/ridgarou/gta-getafe-v2/pull/16) para pyproj superó sus checks y queda aparte del cambio visual.
- El titular envió [las tres series VR](../Mapping/VISUAL_REFERENCE_REQUESTS.md) y señaló la orientación incorrecta de la puerta. Las capturas de Google sirven solo para contextualizar su observación. En alpha.1 la receta aplicaba el marco del lateral a la portada. El frente corto se identificó por la huella r13844099 y la [foto histórica](https://commons.wikimedia.org/wiki/File:Hospital-san-jose2.jpg). Hacer una revisión independiente del Centro sin sustituir el tag publicado. Empezar por `python -m WorldBuilder generate --cell e437900_n4461900` tras ajustar anclaje y colisión. [Siguientes pasos](NEXT_STEPS.md).

## CP-011 · 19 de diciembre de 2026, 17:24 UTC

G05.1 activo en `feature/entrega-centro` sobre [96a29e6](https://github.com/ridgarou/gta-getafe-v2/commit/96a29e6966f4ee805861e179cc85cd0b4d9eb4cb), [#14](https://github.com/ridgarou/gta-getafe-v2/pull/14) integrada tras [CI](https://github.com/ridgarou/gta-getafe-v2/actions/runs/50516373646) y [auditoría](https://github.com/ridgarou/gta-getafe-v2/actions/runs/50516373585). El [runner de preparación](https://github.com/ridgarou/gta-getafe-v2/actions/runs/50516453761) recuperó el MDT05, verificó OSM y adjuntó el ZIP a GitHub. Se publicó [fuentes-centro-v1.0.0](https://github.com/ridgarou/gta-getafe-v2/releases/tag/fuentes-centro-v1.0.0) desde el commit 5f15daf. Descarga anónima verificada con SHA-256 `e8c10fc6d1d687231cc98b676c9eb38d65b424971151ca88a606bedab9684eb2`. Se cotejaron los dos archivos con la caché original, sin diferencias.

En [#13](https://github.com/ridgarou/gta-getafe-v2/pull/13) pasaron [CI](https://github.com/ridgarou/gta-getafe-v2/actions/runs/50516581947), [dependencias](https://github.com/ridgarou/gta-getafe-v2/actions/runs/50516581946) y [reproducción del piloto](https://github.com/ridgarou/gta-getafe-v2/actions/runs/50516581953). El runner regeneró las 100 celdas, obtuvo el mismo GLB y HTML de CP-005 y superó apertura directa con Chromium 158.0.8127.0, movimiento, mapa, recarga, instalación y restauración de fuentes. Esta prueba se distingue de las capturas locales de CP-006. Se incorpora la [galería de control](../Mapping/FidelityReports/Centro/README.md) al mismo ensayo y se prepara la carga al borrador desde una revisión de main. Sin novedades en las tres VR. Pendiente comprobar la revisión definitiva antes de [publicar](../../Tools/Packaging/README.md).

## CP-010 · 19 de diciembre de 2026, 17:18 UTC

G05.1 en `fix/instantanea-centro`. La [PR #14](https://github.com/ridgarou/gta-getafe-v2/pull/14) pasó [CI](https://github.com/ridgarou/gta-getafe-v2/actions/runs/50515933617) y [dependencias](https://github.com/ridgarou/gta-getafe-v2/actions/runs/50515933618) en [f96e335](https://github.com/ridgarou/gta-getafe-v2/commit/f96e3350a833f0b36a030aaffbec3eacaf6b8837). El ZIP del Centro se reconstruyó y recuperó sin conexión desde la caché local. Al [preparar las fuentes en Actions](https://github.com/ridgarou/gta-getafe-v2/actions/runs/50516017211), Overpass resultó inaccesible por red antes de enviar el archivo.

Se incorpora una [prueba espacial derivada](../../Tests/fixtures/centro/README.md) de 1.246.121 bytes sin consultas de red. Se verificaron las 24.997 entidades frente al hash canónico original, patios, vías, conexión peatonal y las tres posiciones VR. Las peticiones siguen pendientes. Próxima comprobación, validar con el runner el relieve y la integridad del borrador antes de su publicación y de integrar #14.

## CP-009 · 19 de diciembre de 2026, 17:11 UTC

G05.1 sigue activo en el hilo y catálogo. Se recuperó `develop` en [5f15daf](https://github.com/ridgarou/gta-getafe-v2/commit/5f15daf0e53ac61dc473eabbff3bedc37ac40ba2) sin cambios locales, una copia de trabajo, sin generación activa. [#12](https://github.com/ridgarou/gta-getafe-v2/pull/12) integrada tras [CI](https://github.com/ridgarou/gta-getafe-v2/actions/runs/50488373978) y [auditoría](https://github.com/ridgarou/gta-getafe-v2/actions/runs/50488373979). Se contrastaron las dos entradas de caché, las diez salidas y la galería completa de CP-008. GLB y HTML conservan los hashes de CP-005. La [PR #13](https://github.com/ridgarou/gta-getafe-v2/pull/13) sigue abierta. [Verificación](https://github.com/ridgarou/gta-getafe-v2/actions/runs/50488474184) y [dependencias](https://github.com/ridgarou/gta-getafe-v2/actions/runs/50488474188) correctas. [Falló la adquisición](https://github.com/ridgarou/gta-getafe-v2/actions/runs/50488474200) por un HTTP 502 de Overpass.

Se crea `fix/instantanea-centro` para desacoplar la reproducción del servicio de origen. Se confirmó que el borrador de fuentes carecía de adjuntos tras recibir un 401 de uploads.github.com desde el entorno local. Pendiente validar su carga mediante Actions y repetir la reproducción completa. [VR-0003](../Mapping/VISUAL_REFERENCE_REQUESTS.md) solicitada para ajustar la plaza de inicio. Ninguna referencia del titular recibida hasta esta revisión.

## CP-008 · 19 de diciembre de 2026, 12:38 UTC

G05.1 activo, [fd99f54](https://github.com/ridgarou/gta-getafe-v2/commit/fd99f549140a7b115e7416b80ae1845aa434cab2) en `feature/distribucion-tecnica` pasó [CI](https://github.com/ridgarou/gta-getafe-v2/actions/runs/50488121034) y [auditoría](https://github.com/ridgarou/gta-getafe-v2/actions/runs/50488121026). La entrega local con galería, 12 adjuntos, pasó sumas, doble instalación y recuperación de fuentes. La galería ocupa 25.983.339 bytes. No hay publicación todavía. Se añadieron controles de promoción con GitHub CLI y verificación de una descarga anónima en Actions. Las 58 pruebas Python y once de Node pasaron localmente. Pendientes los checks remotos del nuevo commit, integración y [promoción](../../Tools/Packaging/README.md).

## CP-007 · 19 de diciembre de 2026, 12:35 UTC

G05.1 activo en la [PR #12](https://github.com/ridgarou/gta-getafe-v2/pull/12), rama `feature/distribucion-tecnica` sobre [fb1ce40](https://github.com/ridgarou/gta-getafe-v2/commit/fb1ce407bc343810c949945f4babeb9caabe22bd). La [verificación general](https://github.com/ridgarou/gta-getafe-v2/actions/runs/50487931990) pasó. El [grafo de dependencias](https://github.com/ridgarou/gta-getafe-v2/actions/runs/50487932060) respondió 403. Se sustituyó esa consulta por control directo de 382 hashes de 11 versiones en PyPI y auditoría npm. Ambos pasaron localmente. Pendiente la nueva CI.

Se instaló el paquete inicial dos veces en un destino limpio, se leyeron los ZIP fuera de la caché original y se reconstruyeron sin red las 100 celdas, sin reutilizar ninguna. La comparación binaria de todo el directorio de exportación fue idéntica. [Informe](../Mapping/FidelityReports/CENTRO.md) y [hashes de 22 imágenes](../Mapping/FidelityReports/v0.1.0-alpha.1.json) listos para validar la galería con el paquete. Próximo paso, completar las pruebas de publicación en [NEXT_STEPS](NEXT_STEPS.md).

## CP-006 · 19 de diciembre de 2026, 12:33 UTC

G05.1 activo en `feature/distribucion-tecnica` tras [e12560e](https://github.com/ridgarou/gta-getafe-v2/commit/e12560e). Se implementaron la distribución técnica, el instalador sin dependencias y el ensayo de instalación offline en el workflow del piloto. Pasaron 51 pruebas Python, incluidas ocho de distribución. Chromium 156.0.8078.79 completó el ensayo de escritorio y el táctil emulado del HTML de CP-005 con intercepción exclusiva del documento, sin peticiones externas ni errores de página. Se generaron doce capturas y continúa el render de la galería. Ambas VR siguen solicitadas.

La variante privada se reconstruyó al cambiar las recetas. Conserva el análisis de agosto de 2026 con 1.249 alturas basadas en plantas catastrales y 111 tipológicas. Su manifiesto pasó la verificación con 911.667 triángulos. La publicación exige el perfil público de 885.563. Siguiente paso en [NEXT_STEPS](NEXT_STEPS.md), comprobar el paquete completo antes de integrar.

## CP-005 · 19 de diciembre de 2026, 12:25 UTC

G05.1 activo, fase 1 en `feature/distribucion-tecnica`. [090ad9b](https://github.com/ridgarou/gta-getafe-v2/commit/090ad9b) incorporó el Asset Manager. Se verifican seis entradas tras añadir `Assets/Original/comercios.json`. Se corrigió el texto acentuado, se separaron ocho escaparates ficticios y se detalló el acceso del Hospitalillo según la vista de 2005. VR-0001 y VR-0002 siguen solicitadas.

La escena de CP-001 queda como referencia anterior. La nueva tiene SHA-256 `5f3f6fdf957475c7dfef9ed9807610b396440cd88e67751dda571b9bc2b0c87e`, 76.356.520 bytes, 885.563 triángulos, 16 materiales y 298 mallas confirmadas en Blender 5.2.6 LTS. Validador glTF sin advertencias ni errores. El control de cinco paradas recorrió 1.523,80 m. El HTML tiene SHA-256 `3f5a7512a0433a97eebc98cb7d635f7296a5be8b1ef8d09dd37262a1eb279170`. Comprobar el resultado de los nuevos renders, las pruebas de navegador y la construcción de los paquetes antes de publicarlos.

## CP-004 · 19 de diciembre de 2026, 12:16 UTC

G01 completado. G05.1 sigue activo. Fase 1 en `feature/distribucion-tecnica` sobre [26d17b9](https://github.com/ridgarou/gta-getafe-v2/commit/26d17b9c6e748aa931a9713b3ae1ae8a1519ce54). La [PR #11](https://github.com/ridgarou/gta-getafe-v2/pull/11) pasó la [ejecución 50486174344](https://github.com/ridgarou/gta-getafe-v2/actions/runs/50486174344) en 78a2162. El checkout limpio validó 33 pruebas Python, once de Node y la coherencia de los documentos. Las consultas de npm audit y pip-audit sobre las versiones fijadas no encontraron vulnerabilidades conocidas. Sin cambios en la región, el HTML o las solicitudes desde CP-003. Sigue pendiente empaquetar y volver a descargar los archivos públicos.

## CP-003 · 19 de diciembre de 2026, 12:08 UTC

G05.1 activo en el hilo y catálogo, fase 1. `feature/continuidad` sobre [88ad303](https://github.com/ridgarou/gta-getafe-v2/commit/88ad3030c21bac92de52a322f5967323ab2e9ead), una copia de trabajo. [PR #10](https://github.com/ridgarou/gta-getafe-v2/pull/10) integrada tras [CI 50485059270](https://github.com/ridgarou/gta-getafe-v2/actions/runs/50485059270) correcta en 402705f. Sin release todavía. Siete issues abiertas. #1–3 para distribución del piloto, #4 requiere Unreal, [#5](https://github.com/ridgarou/gta-getafe-v2/issues/5) registra las dos solicitudes visuales, #6 mantiene abierta la licencia propia y #7 requiere Windows.

El inventario de `Scripts/checkpoint.py` consultó las cinco ramas, PR, issues, hitos, ejecuciones, releases y artefactos, verificó las dos entradas de caché, los diez ficheros del modelo y el hash del HTML. Se conservan las evidencias de CP-001 y CP-002. Se está consolidando la especificación, reglas y documentación. Falta preparar y validar la distribución técnica. El primer paso se mantiene en [NEXT_STEPS](NEXT_STEPS.md).

### Cobertura territorial

| Región | Datos y generación | Modelos y referencias |
|---|---|---|
| Centro, ventana piloto | 1 km² a escala métrica, 100 celdas, 33,4555 km de ejes con 159 nombres, 1.511 huellas, 63 partes, 117 patios | Ayuntamiento, catedral, Hospitalillo y teatro específicos provisionales. 12 referencias históricas, 124 puntos comerciales, ninguna fachada actual certificada |
| Juan de la Cierva | Sin región propia | Pendiente |
| Las Margaritas | Sin región propia | Pendiente |
| La Alhóndiga | Sin región propia | Pendiente |
| San Isidro | Sin región propia | Pendiente |
| Getafe Norte | Sin región propia | Pendiente |
| El Bercial | Sin región propia | Pendiente |
| Sector III | Sin región propia | Pendiente |
| Buenavista | Sin región propia | Pendiente |
| Los Molinos | Sin región propia | Pendiente |
| Perales del Río | Sin región propia | Pendiente |
| Cerro de los Ángeles, polígonos, accesos, campo y río | Delimitación y fuentes pendientes | Pendiente |

Esta matriz es de planificación. Una huella dentro del recorte no acredita cobertura de un barrio. El portal municipal de mapas de participación devolvió HTTP 503. Verificar límites antes de calcular porcentajes administrativos. Las limitaciones transversales se mantienen en [KNOWN_ISSUES](KNOWN_ISSUES.md).

## CP-002 · 19 de diciembre de 2026, 12:03 UTC

G05.1 activo. Recuperación publicada en [42ff6ff](https://github.com/ridgarou/gta-getafe-v2/commit/42ff6ff41fcad1d699e2935d1461e18340054549). Comprobados el HTML de CP-001, el paseo y la interfaz táctil en Chromium 156.0.8078.79 desconectado. Se cargaron los dos documentos interceptados en 9,31 y 9,25 s en esta máquina. Movimiento, mapa, pausa y posición persistente pasaron en ambos ensayos. Cero peticiones externas y cero errores de página. Se añadieron cuatro pruebas de obstáculos y costes en `WorldBuilder/tests/test_walk.py`. Pasaron las 28 pruebas Python, Ruff y Prettier. Se incorporaron los tests JS en `ci.yml` y la apertura directa a `world.yml`. Pendiente contrastar el resultado remoto. Se han solicitado [dos grupos de vistas](../Mapping/VISUAL_REFERENCE_REQUESTS.md) para G07.

## CP-001 · 19 de diciembre de 2026, 11:59 UTC

G05.1 activo en el catálogo y confirmado activo por Codex a las 12:00 UTC, fase 1 y prototipo de exploración. Único árbol de trabajo en `feature/paseo-centro` sobre [7aeea8e](https://github.com/ridgarou/gta-getafe-v2/commit/7aeea8ef6708e3ec4e6800975cd150115166d461), idéntico a `origin/develop` antes de recuperar 4 ficheros modificados y 17 sin seguimiento. [#8](https://github.com/ridgarou/gta-getafe-v2/pull/8) y [#9](https://github.com/ridgarou/gta-getafe-v2/pull/9) integradas. `main` en 74786d1. Ninguna PR abierta, ejecución pendiente, release ni artefacto publicado. Siete incidencias y tres hitos abiertos. No quedaron trabajos activos de generación.

- El piloto [Getafe Centro](../Mapping/PILOT.md) de 1 km², 1.511 huellas, 432 tramos y 4 modelos específicos tiene ambas entradas comprobadas con `python -m WorldBuilder download --offline`. El comando `python -m WorldBuilder verify` confirmó el manifiesto 7a98e569, 298 mallas, 17 materiales y 881.329 triángulos. GLB SHA-256 `d54b75fa8de73a3fb00deb54dec2867ceddebc403d8c9852eccad9265c7335a3`. Ocho renders de Blender terminados. El resto del municipio sigue pendiente.
- Se recuperaron `Viewer/`, `WorldBuilder/walk.py` y la exportación de navegación en `WorldBuilder/generate.py`. El HTML local tiene SHA-256 `24e2cd8c5abe337bc8b8efb3bacb2413a65e5e14eacd09056ff4f8426517a3f5`. El ensayo anterior recorrió 1.523,77 m con el controlador. Once pruebas JS correctas. El ensayo de Chromium de escritorio y móvil con documento interceptado precedía al último ajuste de cámara y colisión. Revalidar ese HTML.
- Último resultado remoto [CI de #9](https://github.com/ridgarou/gta-getafe-v2/actions/runs/50460134519) correcto. Las dos ejecuciones fallidas de 2ab9912 se debieron al YAML. 97f9d64 corrigió el error. La reproducción completa de `world.yml` aún está pendiente. Las reglas de rama no se aplicaron por HTTP 403. Sin motor ni compilación Win64 verificados.
- Próxima tarea y comandos en [NEXT_STEPS](NEXT_STEPS.md).
