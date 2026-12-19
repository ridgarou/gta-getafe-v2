# Getafe Centro · Revisión de diciembre de 2026

**Versión técnica v0.1.0-alpha.1.** El área es una ventana métrica de un kilómetro cuadrado. La verificación de malla y navegación se puede reproducir. Las comparaciones con fotografías son cualitativas y las cuatro reconstrucciones siguen siendo provisionales.

La [galería para descargar](https://github.com/ridgarou/gta-getafe-v2/releases/download/v0.1.0-alpha.1/Getafe-Vistas.zip) contiene tres directorios. En `Antes` y `Blender` se comparan las mismas vistas con los parámetros de [inspect_scene.py](https://github.com/ridgarou/gta-getafe-v2/blob/v0.1.0-alpha.1/Tools/Blender/inspect_scene.py). En `Visor` se documenta el HTML con la interfaz y la iluminación que ve el usuario. Las imágenes proceden de la geometría generada. Las fotografías históricas se consultaron para interpretar las fachadas. El [catálogo](https://github.com/ridgarou/gta-getafe-v2/blob/v0.1.0-alpha.1/WorldData/references/centro.json) recoge fechas, autores y licencias.

## Qué mirar en cada encuadre

| Lugar y referencia | Evidencia propia | Observaciones y límites |
|---|---|---|
| Hospitalillo de San José · [2005](https://commons.wikimedia.org/wiki/File:Hospital-san-jose2.jpg) · r13844099 | Comparar `Antes/hospitalillo.png` y `Blender/hospitalillo.png` | El acceso liso gana un arco de ladrillos radiales, esquinas dentadas, balcón con barrotes y contraventanas. El remate incorpora cornisa y hornacina. Siguen aproximados los muros laterales, pátina, imagen superior y ancho del acceso. Se solicitó VR-0001. |
| Teatro Auditorio Federico García Lorca · [2014](https://commons.wikimedia.org/wiki/File:Getafe_-_Teatro_Auditorio_Federico_Garc%C3%ADa_Lorca_1.jpg) · w413620446 | Comparar `Antes/garcia-lorca.png` y `Blender/garcia-lorca.png` | Corregido el acento de GARCÍA. Se conservan las molduras circulares y la caja de acceso. Revisar colores, anchura de las hojas, señalética y detalles escultóricos. |
| Plaza de la Constitución · [fachada](https://commons.wikimedia.org/wiki/File:Getafe_-_Ayuntamiento_1.jpg) y [reloj](https://commons.wikimedia.org/wiki/File:Getafe_-_Ayuntamiento_2.jpg) de 2014 · w839255755 | `Blender/casa-consistorial.png`, `Blender/plaza.png`, `Visor/plaza.png` | Reconocible por el núcleo del reloj, el vidrio y las filas de huecos. Contrastar la fuente, los soportales y la ocupación actual de la plaza. |
| Catedral de la Magdalena · [oeste](https://commons.wikimedia.org/wiki/File:Getafe_Cathedral_2021_-_West_Facade_Frontal.jpg) y [lateral](https://commons.wikimedia.org/wiki/File:Getafe_Cathedral_2021_-_West_Facade_Side.jpg) de 2021 · w384574582 | `Blender/magdalena.png`, `Visor/catedral.png` | Comprobar el perfil de la torre, el chapitel, los vanos y la altura relativa a las casas. Las molduras y cubiertas se han simplificado. |
| Calle Madrid · [mobiliario de 2003](https://commons.wikimedia.org/wiki/File:Calle_Madrid_%28Getafe%29.jpg) y [toldos de 2005](https://commons.wikimedia.org/wiki/File:Calle-madrid.getafe.jpg) · w407180861 | `Blender/calle.png` | El eje peatonal presenta cambios de pavimento, farolas rojas y arbolado. Los toldos, la vegetación y los ocho tipos de bajo se repiten. Los nombres son ficticios. Falta contrastar ambos lados con VR-0002. |

Las cámaras de los cuatro hitos se sitúan a 1,80 m sobre el modelo de terreno. Se usan focales de 14, 15, 22 y 17 mm respectivamente según la tabla. En la calle se emplean 2,40 m y 25 mm. El gran angular exagera las proporciones cerca de los bordes. Los orígenes y objetivos se conservan en `landmarks.json`, campo `view`, y en el script. Las vistas `centro` y `overview` sitúan las escenas a escala de barrio.

## Controles y alcance

- Blender 5.2.6 LTS, Cycles en CPU, AgX, imágenes de 1600 × 900. En las vistas nuevas, muestreo adaptativo con un máximo de 22 muestras. El modelo anterior tenía 881.329 triángulos, 298 mallas y 17 materiales. El actual tiene 885.563, 298 y 16. Las mejoras añaden 4.234 triángulos. La rotulación de los comercios comparte una textura.
- El validador de Khronos no detectó errores ni advertencias de glTF. El cómputo de 1.359 llamadas de dibujo se refiere a primitivas antes de aplicar la visibilidad de cada cámara. No mide la tasa de fotogramas.
- Las doce capturas proceden de dos sesiones de Chromium en modo desconectado, escritorio a 1366 × 768 y emulación táctil a 390 × 844. Se entregó al navegador únicamente el HTML mediante intercepción local de la petición inicial. El ensayo ejercita movimiento, mapa, pausa y recuperación de la posición. Se verifican por separado las cinco etapas del controlador de marcha. Las imágenes no acreditan pruebas en un teléfono físico ni ejecución en Unreal.
- El fichero `evidencia.json` identifica los modelos, el HTML y cada PNG por SHA-256. Los resultados se pueden cotejar con [el registro de la etiqueta](https://github.com/ridgarou/gta-getafe-v2/blob/v0.1.0-alpha.1/Docs/Mapping/FidelityReports/v0.1.0-alpha.1.json). El muestreo de Cycles y las capturas pueden cambiar al usar otros controladores o versiones.

## Qué falta por contrastar

Las 1.511 huellas incluyen 115 recortadas en el perímetro. Entre las alturas del modelo hay cuatro recetas específicas, una altura explícita, 146 estimaciones a partir del número de plantas y 1.360 por tipología. Las 432 secciones viarias tienen 159 nombres distintos y 412 anchuras por tipología. Los 124 puntos comerciales registrados en OSM no equivalen a 124 fachadas reconstruidas.

Las dos [solicitudes al titular](https://github.com/ridgarou/gta-getafe-v2/blob/main/Docs/Mapping/VISUAL_REFERENCE_REQUESTS.md) siguen pendientes en esta versión. Los cambios se comprobarán con una cámara equivalente, licencia revisada, comparativa de geometría, recorrido y registro de desviaciones en la [incidencia #5](https://github.com/ridgarou/gta-getafe-v2/issues/5).

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0. Obra derivada de MDT05-cob1 2008-2015 CC-BY 4.0 [scne.es](https://www.scne.es/productos.html). Las imágenes y los paquetes llevan avisos de terceros.
