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

La cuadrícula de paso usa celdas de medio metro. Los edificios, masas de agua, algunos muebles, fachadas singulares y el borde bloquean el paso con holgura de 41 cm. El algoritmo A* penaliza zonas que se apartan de las vías y evita esquinas cerradas. El suavizado comprueba cada celda atravesada. El resultado representa desplazamientos virtuales, sin garantía de acceso real, seguridad vial, titularidad ni accesibilidad. La altura del personaje procede de MDT05. No se simulan interiores ni desniveles entre plantas.

## Reproducción desde las fuentes

Tras generar [el piloto](../Mapping/PILOT.md), con Node 24, Python 3.12 y Chromium o Chrome de sistema, use en la raíz los comandos siguientes.

```bash
npm ci --prefix Viewer --ignore-scripts --no-audit --no-fund
npm run check --prefix Viewer
npm test --prefix Viewer
npm run validate --prefix Viewer
npm run walk --prefix Viewer
npm run build --prefix Viewer
python -m pip install --only-binary=:all: --require-hashes -r Viewer/test/requirements.txt
python Viewer/test/smoke.py .world/viewer/Getafe-Centro.html --file --out .world/shots-final
python Viewer/test/smoke.py .world/viewer/Getafe-Centro.html --file --mobile --out .world/shots-final
```

La prueba parte de la plaza, comprueba el bloqueo del viaje en ruta y usa después el mapa libre para visitar las cuatro paradas restantes. Registra las posiciones y el SHA-256 de las nueve imágenes por sesión. La [prueba del controlador](../../Viewer/test/walk.mjs) recorre las cinco etapas a pie sin recurrir al viaje del mapa.

El ensayo con `--file` abre el archivo directamente. Sin esa opción Playwright entrega únicamente el documento de entrada interceptando su URL local. En ambos casos la red queda desconectada y se comprueba que no hay peticiones externas, que funcionan el mapa, el movimiento y el guardado y que se recupera la posición tras recargar. Las capturas son de Chromium. La emulación móvil y SwiftShader permiten comprobar la interfaz, sin medir rendimiento de dispositivos físicos ni de Unreal. Los informes de estos dos entornos deben mantenerse separados.
