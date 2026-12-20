# Postales del Centro

Este visor técnico permite inspeccionar la escena que exporta World Builder y probar la navegación en el navegador. Requiere WebGL 2, JavaScript moderno y descompresión gzip mediante DecompressionStream. Abra el HTML descargado en un navegador de escritorio con aceleración gráfica. El archivo lleva en su interior el modelo, mapa, navegación, relieve, biblioteca, licencias y sonidos sintetizados. La partida se guarda en el almacenamiento local del navegador cuando está disponible. Mover el archivo, cambiar de navegador o abrirlo en modo privado puede impedir su recuperación.

| Acción | Teclado o ratón | Pantalla táctil |
|---|---|---|
| Caminar, correr | WASD o cursores, Mayús | Joystick, mantener botón de correr |
| Mirar, girar, acercar | Arrastrar, Q/E, rueda | Arrastrar en la escena |
| Saltar, agacharse | Espacio, C | Botón de salto |
| Cámara a pie, vista aérea | V, B | Cámara, menú de pausa |
| Ruta, registrar postal | R | Tarjeta de ruta |
| Ampliar mapa | M o minimapa | Minimapa |
| Pausa, volver | Esc, Inicio para la plaza | Pausa, volver a la plaza |
| Ocultar interfaz, pantalla completa | H, F | Ocultar desde la pausa |

En la plaza, pulse R para iniciar la ruta y siga la línea del minimapa. Registre la postal dentro del círculo con línea de visión. Continúe con calle Madrid, Hospitalillo, catedral y teatro. La exploración libre permite viajar a los puntos marcados. La ruta guiada exige caminar. Un destino independiente se puede marcar en el mapa. El menú permite cambiar hora, ciclo solar, sonido y resolución.

En el mapa, **05 · El teatro** sitúa la cámara frente a las cancelas de la fachada de ladrillo. El destino adicional **T · Getafe Central** apunta a la estación desde la plaza de la Unesco. Se puede viajar allí en exploración libre o trazar un camino a pie sin añadir una postal. Al ampliar el plano se centra el punto elegido. El nombre de la plaza tiene preferencia sobre las calles próximas dentro de su perímetro.

La cuadrícula de paso usa celdas de medio metro. Los edificios, masas de agua, algunos muebles, fachadas singulares y el borde bloquean el paso con holgura de 41 cm. El algoritmo A* penaliza zonas que se apartan de las vías y evita esquinas cerradas. El suavizado comprueba cada celda atravesada. El resultado representa desplazamientos virtuales, sin garantía de acceso real, seguridad vial, titularidad ni accesibilidad. La altura del personaje combina el MDT05 con la cota y los siete peldaños del teatro que también generan la malla. No se simulan interiores ni desniveles entre plantas.

## Reproducción desde las fuentes

Tras generar [el piloto](../Mapping/PILOT.md), con Node 24, Python 3.12 y Chromium o Chrome de sistema, use en la raíz los comandos siguientes.

```bash
npm ci --prefix Viewer --ignore-scripts --no-audit --no-fund
npm run check --prefix Viewer
npm test --prefix Viewer
npm run validate --prefix Viewer
npm run walk --prefix Viewer
node Viewer/test/north.mjs
npm run build --prefix Viewer
python -m pip install --only-binary=:all: --require-hashes -r Viewer/test/requirements.txt
python Viewer/test/smoke.py .world/viewer/Getafe-Centro.html --file --out .world/shots-final
python Viewer/test/smoke.py .world/viewer/Getafe-Centro.html --file --mobile --out .world/shots-final
```

La prueba parte de la plaza, comprueba el bloqueo del viaje en ruta y usa después el mapa libre para visitar las cuatro paradas restantes y la estación. Registra las posiciones y el SHA-256 de las diez imágenes por sesión. La [prueba del controlador](../../Viewer/test/walk.mjs) recorre las cinco etapas a pie sin recurrir al viaje del mapa. La [prueba de Ramón y Cajal](../../Viewer/test/north.mjs) parte del teatro, comprueba pasamanos, subida, guardado en el rellano, descenso y llegada hasta el exterior de Getafe Central.

El ensayo con `--file` abre el archivo directamente. Sin esa opción Playwright entrega únicamente el documento de entrada interceptando su URL local. En ambos casos la red queda desconectada y se comprueba que no hay peticiones externas, que funcionan el mapa, el movimiento y el guardado y que se recupera la posición tras recargar. Las capturas son de Chromium. La emulación móvil y SwiftShader permiten comprobar la interfaz, sin medir rendimiento de dispositivos físicos ni de Unreal. Los informes de estos dos entornos deben mantenerse separados.

## Reabrir las postales de la versión instalada

Tras [verificar e instalar la región y el visor](../../Tools/Packaging/README.md) en un destino local, ejecutar el siguiente ensayo desde el mismo código del recorrido.

```bash
python Viewer/test/postcards.py .world/installed-test/v0.1.0-alpha.3 --file
```

El controlador de Node recorre físicamente la cuadrícula de paso virtual con la función de movimiento del visor. La opción `--arrivals` de `walk.mjs` conserva el estado justo antes de registrar cada postal. El ensayo abre el HTML instalado sin red en cinco perfiles efímeros de Chromium, cada uno con el estado calculado para esa llegada. Pulsa R, comprueba el título, la historia, el orden y la activación del siguiente punto. Al final vuelve a abrir la pestaña en el último perfil, sin introducir ningún estado, comprueba las cinco postales y vuelve a iniciar la ruta.

El registro separa la navegación continua del controlador y las pruebas de la interfaz por llegada. Devuelve SHA-256 del HTML, versión del navegador, modo de apertura y distancia. Se puede omitir `--file` para el diagnóstico local con el documento interceptado. La prueba usa exclusivamente almacenamiento temporal del ensayo. La etiqueta de alpha.2 incluye la marcha de Node y la prueba de controles. Esta ampliación se incorporó al seguimiento de la entrega.
