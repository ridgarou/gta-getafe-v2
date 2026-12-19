# Referencias visuales solicitadas al propietario

Ruta única por el Centro. Se puede empezar en la plaza, seguir por calle Madrid y terminar en el Hospitalillo. Los tres puntos se pueden documentar en la misma visita. Las coordenadas WGS84 indican puntos de observación aproximados calculados a partir de los tramos OSM del piloto, en orden latitud y longitud. Elige la posición segura más próxima, siempre en espacio público.

| ID | Estado | Alta y petición | Recepción | Prioridad | Objetivo, tarea | Resultado y nivel actual |
|---|---|---|---|---|---|---|
| VR-0001 | Requested | 2026-12-19 | Pendiente | Alta | G07 · [#5](https://github.com/ridgarou/gta-getafe-v2/issues/5) | Portada provisional B, faltan dos ángulos para aspirar a A |
| VR-0002 | Requested | 2026-12-19 | Pendiente | Alta | G07 · [#5](https://github.com/ridgarou/gta-getafe-v2/issues/5) | Fachadas C y bajos ficticios, faltan dos vistas para aspirar a B |
| VR-0003 | Requested | 2026-12-19 | Pendiente | Media | G07 · [#5](https://github.com/ridgarou/gta-getafe-v2/issues/5) | Casa consistorial provisional B, falta una vista actual para ajustar el acceso y la plaza |

Siguen pendientes las cinco vistas de las tres solicitudes. No se han recibido ni aplicado imágenes del propietario. Las [fichas históricas](../../WorldData/references/centro.json) son la base del primer modelo. Ninguna petición impide completar G05.1.

## VR-0001 · Hospitalillo de San José

**Centro, calle del Hospital de San José**, frente al arco. Punto 40.306278, −3.730617. [Tramo en OSM](https://www.openstreetmap.org/way/124281993) · [Google Maps](https://www.google.com/maps/search/?api=1&query=40.306278%2C-3.730617) · [buscar panorama al sureste](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=40.306278%2C-3.730617&heading=148&pitch=0).

El modelo `hospitalillo` sobre [r13844099](https://www.openstreetmap.org/relation/13844099) se apoya en una vista histórica de 2005. Falta comprobar el encuentro entre portada, cornisa y alas contiguas.

1. Desde la acera opuesta, cámara a altura de ojos hacia el sureste y lo más frontal posible. Incluir la fachada desde el suelo hasta la cubierta, los dos extremos y la primera ventana de cada inmueble vecino. Se deben distinguir dinteles, materiales y ritmo de huecos.
2. Avanzar unos ocho metros por la misma acera en dirección a calle Madrid. Girar hacia el arco, aproximadamente al este-sureste. Interesan el vuelo del balcón, profundidad del acceso, remates y color del zócalo. Evitar fotografiar a quienes entren o salgan.

## VR-0002 · Calle Madrid entre plaza de la Constitución y calle del Hospital de San José

**Centro, eje peatonal**, punto 40.305831, −3.731471. [Tramo w407180861](https://www.openstreetmap.org/way/407180861) · [Google Maps](https://www.google.com/maps/search/?api=1&query=40.305831%2C-3.731471) · [buscar panorama al noreste](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=40.305831%2C-3.731471&heading=34&pitch=0).

Las referencias de 2003 y 2005 dejan dudas sobre los locales, toldos, pavimento, mobiliario y arbolado actuales. Se quiere ajustar la receta de fachadas de calle Madrid y la disposición de farolas de este tramo.

1. Desde el punto indicado, mirando al noreste hacia la intersección del Hospitalillo. Vista general nítida con ambas aceras, cornisas, balcones y bajos próximos, sin zoom digital. Deben apreciarse la separación de vanos y la anchura del pavimento central.
2. Desde el mismo lugar, girar hacia el suroeste, hacia la plaza. Incluir un módulo completo de escaparate por lado, toldos y farolas. Basta con distinguir formas y colores. Los nombres y logotipos requieren revisión separada.

## VR-0003 · Vista inicial de la Casa Consistorial

**Centro, plaza de la Constitución**, punto 40.305279, −3.731818 en la [plaza peatonal w93651763](https://www.openstreetmap.org/way/93651763), junto al eje [w28747132](https://www.openstreetmap.org/way/28747132). [Google Maps](https://www.google.com/maps/search/?api=1&query=40.305279%2C-3.731818) · [buscar panorama al oeste-noroeste](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=40.305279%2C-3.731818&heading=283&pitch=0).

El modelo `casa-consistorial` sobre [w839255755](https://www.openstreetmap.org/way/839255755) se ve al empezar el paseo. En las vistas históricas la fuente oculta parte del acceso. Se quiere contrastar el frente de los soportales y la posición actual de los elementos de la plaza. Este punto corresponde a la cámara de Blender, 11 m al este y 102 m al sur del origen local del piloto. Se comprobó contra el área peatonal de OSM.

1. Una foto horizontal propia desde el lado este de la plaza, a la altura de los ojos, mirando hacia el oeste y ligeramente al norte (283°). Intentar abarcar desde el pavimento junto a la fuente hasta el reloj, con los soportales y la esquina acristalada nítidos. Evitar el zoom digital y las personas identificables. Si la fuente tapa el acceso, desplazarse unos pasos lateralmente por la plaza y anotar hacia qué lado. También ayuda una descripción de los cambios desde 2014.

## Cómo colaborar

Sirven fotografías propias recientes o descripciones originales de los cambios. Como nombres opcionales, `VR-0001_01_frontal.jpg` y `VR-0002_02_plaza.jpg`. Indicar fecha aproximada, lugar, autoría y permisos concretos para observación, adaptación o redistribución, por separado. Evitar matrículas, caras, menores, interiores, accesos restringidos y metadatos personales. Compartir en un canal privado. Las issues son públicas y se reservan al seguimiento.

Se han usado los [formatos oficiales de enlaces](https://developers.google.com/maps/documentation/urls/get-started) con coordenadas propias del piloto. Las consultas de Google Maps devolvieron HTTP 429. Los enlaces a Street View son búsquedas por punto y dirección, sin panorama identificado ni cobertura confirmada. Usarlos únicamente para orientarse conforme a las [condiciones de Google](https://www.google.com/help/terms_maps/). No aportar capturas, texturas, mediciones, geometría ni extracciones de esos servicios.

## Seguimiento

Asignar un ID consecutivo que nunca se reutilice. Registrar la fecha de cada transición y las vistas pendientes. `Pending` significa identificada, `Requested` comunicada, `Received` recibida, `Insufficient` en espera de una perspectiva concreta, `Validated` con calidad, permisos y posición comprobados, `Implemented` aplicada en un cambio de modelo verificable y `Closed` finalizada o descartada con motivo. Prioridad crítica si impide una aceptación, alta para hitos o ejes reconocibles, media para una mejora apreciable y baja para detalles secundarios. Agrupar por recorrido y evitar pedir vistas ya suficientes.

Al recibir material, contrastar fecha, derechos, posición, escala, proporciones, colores y contradicciones. Guardar solo la información imprescindible. Mantener el ID de la receta, regenerar la celda, colisión y niveles de detalle afectados, guardar comparación antes/después con la misma cámara, citar commit, pruebas y vista en motor si existe, y actualizar esta tabla y la issue. Una imagen recibida por sí sola no acredita una mejora.
