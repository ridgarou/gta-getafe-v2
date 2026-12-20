# Registro de cambios

## [v0.1.0-alpha.2](https://github.com/ridgarou/gta-getafe-v2/releases/tag/v0.1.0-alpha.2) · 20 de diciembre de 2026 · Del Ayuntamiento al Hospitalillo

- La [PR #18](https://github.com/ridgarou/gta-getafe-v2/pull/18) corrige la posición del portal del Hospitalillo, su colisión y la tercera parada. La puerta, el arco de ladrillo, el balcón y la hornacina ocupan el frente corto. El ala sigue el contorno del patio.
- El tramo de calle Madrid incorpora una franja longitudinal, bajos a cota de acera, terrazas, farolas y un mirador en el cruce de Leganés. Se ajustan los jardines de la plaza, la fuente y el acceso al Ayuntamiento. El informe de calidad distingue datos cartográficos y estimaciones.
- El visor y el instalador conservan su funcionamiento local. El comparador incluye ocho pares de renders y 18 capturas de las dos pruebas en Chromium. El inventario se verifica por versión y permite conservar alpha.1 instalada. La [PR #17](https://github.com/ridgarou/gta-getafe-v2/pull/17) incorporó al checkpoint la validación del registro de GitHub y la copia descargada.
- Misma superficie e instantánea de OSM y MDT05. Ahora hay 913.634 triángulos, 17 materiales y 1.371 llamadas de dibujo en la malla completa. La ruta de control suma 1.521,45 m. La escala y el acabado de los alzados precisan comprobación en campo. La importación en Unreal y el paquete de Windows siguen pendientes.

## [v0.1.0-alpha.1](https://github.com/ridgarou/gta-getafe-v2/releases/tag/v0.1.0-alpha.1) · 19 de diciembre de 2026 · Getafe World Builder

Primera entrega técnica del generador, el visor sin conexión y los paquetes del Centro.

### Funciones y fidelidad geográfica

- [#8](https://github.com/ridgarou/gta-getafe-v2/pull/8) incorpora CLI, manifiesto, fuentes OSM y MDT05, PROJ, recorte métrico, edificios con patios, grafos, informes y comparación privada con Catastro.
- [#9](https://github.com/ridgarou/gta-getafe-v2/pull/9) incorpora GLB, terreno, volúmenes y cuatro hitos específicos, mobiliario, materiales propios, catálogo de referencias y revisión en Blender.
- [#10](https://github.com/ridgarou/gta-getafe-v2/pull/10) incorpora el visor HTML local con dos cámaras a pie, vista aérea, calidades, mapa, guía, guardado y cinco paradas. Permite revisar el escenario antes de probarlo en el motor.

### Correcciones y rendimiento

- Se corrigió el YAML de las instalaciones con hashes. Se evitó la evaluación dinámica en el ensayo CSP y el paso diagonal por esquinas cerradas durante el cálculo de rutas.
- Caché verificable por celdas, simplificación de rutas, sombras estáticas y descarte por distancia. Sin mediciones representativas de FPS en Windows.
- Se corrigieron los acentos de los rótulos del teatro y la cafetería. El Hospitalillo incorpora ladrillo radial, contraventanas, barandilla y remate inspirados en la referencia histórica de 2005.
- Al agrupar los ocho tipos de bajo en una textura, las llamadas de dibujo estimadas por Khronos pasaron de 1.610 a 1.359 para los mismos 885.563 triángulos. Un cambio de texto en el catálogo permite reutilizar la geometría.

### Infraestructura y compatibilidad

- CI de Python y JavaScript en GitHub Free, generación en workflow separado, acciones por SHA, políticas de almacenamiento, especificación consolidada y checkpoints.
- Asset Manager con comprobación de licencias, caché y marcas de instalación. El instalador comprueba el SHA-256 de los ZIP y de cada fichero antes de aceptar una versión. Las instalaciones modificadas se conservan.
- Se recuperaron las entradas desde la [instantánea del Centro](https://github.com/ridgarou/gta-getafe-v2/releases/tag/fuentes-centro-v1.0.0) y se comprobó la apertura directa sin red en un runner público. Un 502 de Overpass ya no impide reproducir la edición. Se incorporaron la prueba con datos reales y la galería de referencia.
- Primera versión del formato de partida local. No hay una versión jugable anterior que migrar. Unreal, cooking y distribución de juego permanecen pendientes.
