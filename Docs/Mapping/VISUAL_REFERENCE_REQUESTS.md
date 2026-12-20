# Referencias visuales solicitadas al propietario

La primera serie cubre tres puntos del Centro. Se puede empezar en la plaza, seguir por calle Madrid y terminar en el Hospitalillo. Los tres puntos se pueden documentar en la misma visita. Las coordenadas WGS84 indican puntos de observación aproximados calculados a partir de los tramos OSM del piloto, en orden latitud y longitud. Elige la posición segura más próxima, siempre en espacio público.

| ID | Estado | Alta y petición | Recepción | Prioridad | Objetivo, tarea | Resultado y nivel actual |
|---|---|---|---|---|---|---|
| VR-0001 | Implemented | 2026-12-19 | 2026-12-19 | Alta | G07 · [#5](https://github.com/ridgarou/gta-getafe-v2/issues/5) | B provisional. Portal en el frente corto, ala y colisión corregidas. Falta contraste opcional |
| VR-0002 | Implemented | 2026-12-19 | 2026-12-19 | Alta | G07 · [#5](https://github.com/ridgarou/gta-getafe-v2/issues/5) | B provisional en el tramo. Canal, bancos, terrazas, mirador, toldos y bajos revisados |
| VR-0003 | Implemented | 2026-12-19 | 2026-12-19 | Media | G07 · [#5](https://github.com/ridgarou/gta-getafe-v2/issues/5) | B provisional. Acceso despejado, vaso cuadrado y jardines cartografiados |
| VR-0004 | Requested | 2026-12-20 | Pendiente | Media | G07 · [#5](https://github.com/ridgarou/gta-getafe-v2/issues/5) | B provisional. Acceso y materiales actuales del teatro |

El 19 de diciembre de 2026 se recibieron las tres series, con imágenes a pie de calle de mayo de 2025 y vistas aéreas del servicio de Google. Permiten entender qué zonas señala el titular. Hay perspectivas repetidas, oclusiones y rótulos superpuestos. No se acredita la situación de diciembre de 2026. Se excluyen del repositorio, mediciones, texturas, modelos derivados y distribuciones. Se mantienen los [criterios de licencias](../Licensing/README.md). Las modificaciones se fundamentan en OSM, MDT05, [referencias de procedencia conocida](../../WorldData/references/centro.json) y diseño propio.

El 19 de diciembre pasaron de `Received` a `Implemented` tras regenerar la malla, verificar la colisión, recorrer las cinco etapas y revisar perspectivas equivalentes en Blender. Ver [#18](https://github.com/ridgarou/gta-getafe-v2/pull/18) e [informe de comparación](FidelityReports/PORTADA.md). El estado refleja los cambios propios y conserva pendiente la comprobación de la realidad actual. No otorga permisos sobre el material recibido.

**VR-0001** sigue siendo el contraste prioritario. El 20 de diciembre se pidió una segunda vista opcional, **VR-0004**, para la última parada del paseo. Las descripciones siguientes conservan la trazabilidad del recorrido original. No hacen falta más capturas de Google ni repetir la serie.

## VR-0001 · Hospitalillo de San José

**Centro, calle del Hospital de San José** · [Tramo en OSM](https://www.openstreetmap.org/way/124281993). El punto inicial 40.306278, −3.730617 miraba al lateral. El titular confirmó que el portal está en otro paño. La [huella r13844099](https://www.openstreetmap.org/relation/13844099) distingue un frente corto junto a la medianera occidental. La [foto de 2005](https://commons.wikimedia.org/wiki/File:Hospital-san-jose2.jpg) muestra el arco, un balcón y la esquina del ala larga.

**Petición ajustada el 19 de diciembre** · Una foto propia desde [40.306259, −3.730711](https://www.google.com/maps/search/?api=1&query=40.306259%2C-3.730711), llegando desde calle Madrid y mirando al este-sureste. Desde espacio público, a la altura de los ojos, intentar encuadrar en una sola toma el arco, su remate y el arranque del muro largo. Ayuda a evaluar la unión de los dos paños y el vuelo del balcón de `hospitalillo`. Una descripción original tomada sobre el terreno también sirve. La corrección geométrica puede avanzar con la información independiente disponible.

## VR-0002 · Calle Madrid entre plaza de la Constitución y calle del Hospital de San José

**Centro, eje peatonal**, punto 40.305831, −3.731471. [Tramo w407180861](https://www.openstreetmap.org/way/407180861) · [Google Maps](https://www.google.com/maps/search/?api=1&query=40.305831%2C-3.731471) · [buscar panorama al noreste](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=40.305831%2C-3.731471&heading=34&pitch=0).

**Encuadres recibidos**. Las referencias de 2003 y 2005 dejan dudas sobre los locales, toldos, pavimento, mobiliario y arbolado actuales. Se quiere ajustar la receta de fachadas de calle Madrid y la disposición de farolas de este tramo.

1. Desde el punto indicado, mirando al noreste hacia la intersección del Hospitalillo. Vista general nítida con ambas aceras, cornisas, balcones y bajos próximos, sin zoom digital. Deben apreciarse la separación de vanos y la anchura del pavimento central.
2. Desde el mismo lugar, girar hacia el suroeste, hacia la plaza. Incluir un módulo completo de escaparate por lado, toldos y farolas. Basta con distinguir formas y colores. Los nombres y logotipos requieren revisión separada.

## VR-0003 · Vista inicial de la Casa Consistorial

**Centro, plaza de la Constitución**, punto 40.305279, −3.731818 en la [plaza peatonal w93651763](https://www.openstreetmap.org/way/93651763), junto al eje [w28747132](https://www.openstreetmap.org/way/28747132). [Google Maps](https://www.google.com/maps/search/?api=1&query=40.305279%2C-3.731818) · [buscar panorama al oeste-noroeste](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=40.305279%2C-3.731818&heading=283&pitch=0).

**Encuadres recibidos**. El modelo `casa-consistorial` sobre [w839255755](https://www.openstreetmap.org/way/839255755) se ve al empezar el paseo. En las vistas históricas la fuente oculta parte del acceso. Se quiere contrastar el frente de los soportales y la posición actual de los elementos de la plaza. Este punto corresponde a la cámara de Blender, 11 m al este y 102 m al sur del origen local del piloto. Se comprobó contra el área peatonal de OSM.

1. Una foto horizontal propia desde el lado este de la plaza, a la altura de los ojos, mirando hacia el oeste y ligeramente al norte (283°). Intentar abarcar desde el pavimento junto a la fuente hasta el reloj, con los soportales y la esquina acristalada nítidos. Evitar el zoom digital y las personas identificables. Si la fuente tapa el acceso, desplazarse unos pasos lateralmente por la plaza y anotar hacia qué lado. También ayuda una descripción de los cambios desde 2014.

## VR-0004 · Teatro Auditorio Federico García Lorca

**Centro, calle Ramón y Cajal** · [w413620446](https://www.openstreetmap.org/way/413620446) en [w28095295](https://www.openstreetmap.org/way/28095295). [Ubicación aproximada de la cámara](https://www.google.com/maps/search/?api=1&query=40.309871%2C-3.732280) · [buscar panorama al noreste](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=40.309871%2C-3.732280&heading=38&pitch=5). Las dos vistas de [frente](https://commons.wikimedia.org/wiki/File:Getafe_-_Teatro_Auditorio_Federico_Garc%C3%ADa_Lorca_1.jpg) y [acceso](https://commons.wikimedia.org/wiki/File:Getafe_-_Teatro_Auditorio_Federico_Garc%C3%ADa_Lorca_2.jpg) son del 1 de agosto de 2014.

**Petición del 20 de diciembre** · Una foto horizontal propia desde la acera opuesta, cerca de 40.309871, −3.732280, mirando al noreste, unos 38°. El punto se corresponde con la cámara `garcia-lorca` de Blender y queda a unos 7,6 m del eje de la calle en OSM. Mantenerse en la acera y desplazarse si hace falta. Incluir a la altura de los ojos las puertas, el zócalo gris, el saliente del rótulo y las molduras circulares. Interesan las proporciones, los colores y los materiales actuales. También sirve una descripción propia. La validación de la posición cartográfica no acredita visibilidad ni seguridad en la calle. La petición no impide comprobar el piloto técnico.

## Cómo colaborar

Sirven fotografías propias recientes o descripciones originales de los cambios. Como nombres opcionales, `VR-0001_01_frontal.jpg` y `VR-0002_02_plaza.jpg`. Indicar fecha aproximada, lugar, autoría y permisos concretos para observación, adaptación o redistribución, por separado. Evitar matrículas, caras, menores, interiores, accesos restringidos y metadatos personales. Compartir en un canal privado. Las issues son públicas y se reservan al seguimiento.

Se han usado los [formatos oficiales de enlaces](https://developers.google.com/maps/documentation/urls/get-started) con coordenadas propias del piloto. Las consultas de Google Maps devolvieron HTTP 429. Los enlaces a Street View son búsquedas por punto y dirección, sin panorama identificado ni cobertura confirmada. Usarlos únicamente para orientarse conforme a las [condiciones de Google](https://www.google.com/help/terms_maps/). No aportar capturas, texturas, mediciones, geometría ni extracciones de esos servicios.

## Seguimiento

Asignar un ID consecutivo que nunca se reutilice. Registrar la fecha de cada transición y las vistas pendientes. `Pending` significa identificada, `Requested` comunicada, `Received` recibida, `Insufficient` en espera de una perspectiva concreta, `Validated` con calidad, permisos y posición comprobados, `Implemented` aplicada en un cambio de modelo verificable y `Closed` finalizada o descartada con motivo. Prioridad crítica si impide una aceptación, alta para hitos o ejes reconocibles, media para una mejora apreciable y baja para detalles secundarios. Agrupar por recorrido y evitar pedir vistas ya suficientes.

Al recibir material, contrastar fecha, derechos, posición, escala, proporciones, colores y contradicciones. Guardar solo la información imprescindible. Mantener el ID de la receta, regenerar la celda, colisión y niveles de detalle afectados, guardar comparación antes/después con la misma cámara, citar commit, pruebas y vista en motor si existe, y actualizar esta tabla y la issue. Una imagen recibida por sí sola no acredita una mejora.
