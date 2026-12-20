# Getafe Centro · Postales del Centro

**Entrega técnica v0.1.0-alpha.3.** Visor 3D autónomo y datos para desarrollo. La entrega de Windows con Unreal Engine tiene pruebas y requisitos propios pendientes.

## Paseo de cinco paradas

1. Guarda [Getafe-Centro.html](https://github.com/ridgarou/gta-getafe-v2/releases/download/v0.1.0-alpha.3/Getafe-Centro.html) y comprueba su SHA-256 con la referencia de la [publicación](https://github.com/ridgarou/gta-getafe-v2/releases/tag/v0.1.0-alpha.3). En PowerShell ejecuta `Get-FileHash .\Getafe-Centro.html -Algorithm SHA256`.
2. Abre el archivo guardado con doble clic en un navegador de escritorio actual con JavaScript, WebGL 2, aceleración de gráficos y DecompressionStream. Permite la apertura local únicamente si tu dispositivo lo admite. El primer arranque descomprime el mapa. No requiere servidor, cuenta ni conexión. Si el navegador bloquea los archivos locales, usa la galería o prueba en otro equipo autorizado.
3. Pulsa **R** en la plaza de la Constitución. Sigue el trazado del minimapa y registra cada postal dentro del círculo con vista libre. El paseo recorre la plaza, calle Madrid, Hospitalillo de San José, catedral de la Magdalena y teatro Federico García Lorca. En exploración libre puedes marcar un destino o viajar por el mapa. La ruta guiada se recorre a pie.

## Visitar las novedades directamente

En exploración libre, pulsa **M** o toca el minimapa. Elige un destino y selecciona **Ir al lugar**. Si estás siguiendo las postales, usa **Quitar destino** para volver a la exploración libre. Las postales registradas se conservan.

- **05 · El teatro** mira a la entrada de ladrillo. Avanza entre las barandillas hasta las cancelas. Gira a la derecha para ver el edificio claro del auditorio con su rótulo curvo.
- **T · Getafe Central** te sitúa en la plaza de la Unesco. La estación se visita aparte de las cinco postales.
- **03 · Hospitalillo** te coloca frente al arco, en el lado corto hacia calle Madrid. Pulsa **V** para verlo en primera persona.
- **01 · La plaza** y **02 · Calle Madrid** permiten recorrer el acceso del Ayuntamiento, el paseo y el cruce con Leganés.

| Acción | Teclado o ratón |
|---|---|
| Caminar y correr | WASD o cursores y Mayús |
| Mirar, girar y acercar | Arrastrar, Q/E y rueda |
| Saltar y agacharse | Espacio y C |
| Cambiar cámara y pasar a vista aérea | V y B |
| Mapa y postal | M y R |
| Pausa y volver a la plaza | Esc e Inicio |
| Ocultar la interfaz y pantalla completa | H y F |

En pantalla táctil usa el joystick, arrastra para mirar y toca la tarjeta de ruta o el minimapa. En la pausa puedes ajustar la resolución, el sonido y el ciclo solar. Si tu navegador permite almacenar datos locales, conserva la posición y el progreso. Mover el HTML, cambiar de perfil, borrar los datos o usar una sesión privada puede impedir su recuperación.

La navegación muestra un entorno virtual. Las pendientes, accesos, aceras, anchuras y alturas son aproximaciones. Evita usar el recorrido como ruta peatonal real. Los comercios representados con rótulo son ficticios.

## Archivos independientes

- **Getafe-Mapa.zip** contiene la escena `scene.glb`, los datos derivados de OSM, grafo, relieve, puntos de interés, campo de paso, informe y manifiesto de la región. Importa el GLB en Blender con su importador glTF. El origen se expresa en metros de ETRS89 / UTM 30N, E 437800, N 4462000, cota 625.
- **Getafe-Fuentes.zip** contiene la instantánea canónica de OSM, el MDT05, datos de control y avisos. Permite reconstruir el modelo con el código de la etiqueta, incluso cuando un proveedor de origen ha cambiado.
- **[Getafe-Vistas.zip](https://github.com/ridgarou/gta-getafe-v2/releases/download/v0.1.0-alpha.3/Getafe-Vistas.zip)** incluye 44 imágenes, sus hashes y un comparador sin conexión. Extrae el ZIP completo y abre `Comparar.html`. Arrastra la línea o usa las flechas del teclado para recorrer doce parejas de Blender. Con las pestañas **Escritorio** y **Móvil** verás las capturas del propio paseo en Chromium. La segunda usa emulación. Las carpetas Antes, Blender y Visor se pueden consultar directamente.
- **Calidad.json** detalla la cobertura y las estimaciones. Consulta también los avisos y el historial de cambios.
- **manifest.json** identifica el commit, herramientas, evidencias, tamaños y hashes internos y externos. **SHA256SUMS.txt** incluye el propio manifiesto. Comprueba el hash del manifiesto mediante una fuente de confianza independiente. Las sumas detectan errores y no sustituyen una firma digital.

## Descarga y recuperación opcionales

Puedes hacerlo todo a mano. Para automatizarlo usa Python 3.12 y `getafe.py` de la etiqueta tras comprobar su procedencia. No necesita instalar bibliotecas. Desde una carpeta de trabajo propia ejecuta estos comandos. Sustituye HASH por los 64 dígitos SHA-256 en minúsculas del manifiesto de esta versión.

```bash
python getafe.py list
python getafe.py fetch --manifest-sha256 HASH --packages visor mapa
python getafe.py verify --manifest-sha256 HASH --packages visor mapa
python getafe.py install --manifest-sha256 HASH --packages visor mapa
```

Por defecto, usa `Descargas-Getafe/v0.1.0-alpha.3` para la caché y `Getafe/v0.1.0-alpha.3` para la instalación. Selecciona también `fuentes`, `vistas` o usa `todo` en los tres comandos. Cambia la caché con `--dir` y la carpeta de instalación con `--target`. Si ya descargaste a mano los archivos, incluye el manifiesto, las sumas, estas instrucciones y los avisos en la misma carpeta que los paquetes elegidos. Usa directamente `verify` e `install` con `--dir` sin acceso a red.

Si se interrumpe una descarga, repite `fetch`. Se comprueba cada fichero completo y solo se vuelven a descargar los paquetes ausentes o dañados y los metadatos de control. Si se modificó una instalación, consérvala y elige otro destino. Las versiones se instalan en paralelo. Para volver a una anterior, abre el HTML de su carpeta. Desinstala solo las carpetas de la versión elegida después de conservar tus archivos personales.

Para regenerar la región, consulta el [procedimiento de la etiqueta](https://github.com/ridgarou/gta-getafe-v2/blob/v0.1.0-alpha.3/Docs/Mapping/PILOT.md). Con las dependencias ya instaladas reemplaza la descarga inicial por `python -m WorldBuilder download --offline --sources RUTA`, donde RUTA es el directorio extraído Getafe-Fuentes. Deja los créditos junto a los paquetes.

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0. Obra derivada de MDT05-cob1 2008-2015 CC-BY 4.0 [scne.es](https://www.scne.es/productos.html). Three.js se incluye bajo su licencia MIT. Los términos de terceros se detallan en THIRD_PARTY_NOTICES.md. La licencia definitiva del material propio sigue pendiente.

[Comunicar un problema](https://github.com/ridgarou/gta-getafe-v2/issues) con versión, navegador, sistema, paso que falla y mensaje sin datos personales.
