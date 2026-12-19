# Objetivos de Getafe

Este catálogo conserva el alcance aunque cambien el hilo o el equipo. El Goal nativo de Codex es un estado de ejecución independiente. Ver el [último checkpoint](Docs/Development/PROJECT_STATUS.md) y [cómo continuar](Docs/Development/NEXT_STEPS.md).

## Criterios comunes

Estados válidos `Pending`, `Active`, `Paused`, `Blocked`, `Completed` y `Cancelled`. Cada fila limita el resultado y sus dependencias. Se completa al pasar **todas** sus pruebas y enlazar los artefactos, PR o registro de verificación en el estado. Un plan, una compilación aislada, una referencia recibida o un plazo vencido no cumplen una aceptación. Pausar si se cambia de frente. Bloquear cuando la dependencia indicada impida probar el resultado y se hayan agotado las vías autorizadas. Registrar motivo y condición de desbloqueo.

Rigen [seguridad](SECURITY.md), coste cero, licencia por capa, recuperación sin sobrescribir trabajo y [especificación](PROJECT_SPEC.md). En fidelidad son obligatorios el ID persistente, derechos, estado de las [VR](Docs/Mapping/VISUAL_REFERENCE_REQUESTS.md), evidencia comparable y conservación de cambios manuales. Una petición pendiente solo bloquea la aceptación visual que depende de ella. Los números de incidencia y de hito remiten a [GitHub](https://github.com/ridgarou/gta-getafe-v2/issues). Los hitos posteriores al tercero son propuestas sin issue o release hasta validar el anterior.

## Registro

| Goal y nombre | Estado | Resultado y alcance | Dependencia o bloqueo | Prueba de aceptación y evidencia entregable | Issue · hito o versión |
|---|---|---|---|---|---|
| G01 · Continuidad | Completed | Recuperar estado, reglas y especificación consultables sin historial del chat | Git y lectura pública | Comando de checkpoint en checkout limpio, enlaces y catálogo comprobados, [PR #11](https://github.com/ridgarou/gta-getafe-v2/pull/11) y [CI](https://github.com/ridgarou/gta-getafe-v2/actions/runs/50486174344) | #3 · 1 |
| G02 · World Builder | Completed | CLI reproducible para un piloto por región | Python 3.12 y dependencias con hash | Validar rechazo de datos corruptos, informes y uso local en [#8](https://github.com/ridgarou/gta-getafe-v2/pull/8) | #1 · 1 |
| G03 · Cartografía | Completed | Instantánea de OSM y relieve IGN, capas independientes y grafo | Fuentes autorizadas y CRS | Verificar SHA, coordenadas, patios y red. [Resultados del piloto](Docs/Mapping/PILOT.md), CP-001 | #1 · 1 |
| G04 · Primer kilómetro cuadrado | Completed | GLB de superficie, volúmenes y cuatro hitos con recetas | G03 y procedencia conocida | Comprobar GLB, Blender, caché y cuatro recetas. [#9](https://github.com/ridgarou/gta-getafe-v2/pull/9) y CP-001 | #2 · 1 |
| G05.1 · Paseo técnico | Active | Visor autónomo y paquete verificable del Centro | G01–G04 y permisos de distribución | Detalle más abajo. [PR #10](https://github.com/ridgarou/gta-getafe-v2/pull/10) prueba la integración del visor | #1–3 · 1 · v0.1.0-alpha.1 |
| G05.2 · Importación | Blocked | Activar en UE la plaza y calle Madrid con malla, materiales y colisión | Editor, licencia, SDK y máquina autorizados | Compilar Editor, importar dos veces sin duplicados, medir escala, ejes, cota, contacto y spawn. Log y captura UE por SHA | #4 · 2 · v0.2.0 |
| G06 · Primer paseo Windows | Pending | Recorrido a pie en paquete portable con cámara, salto, controles y mapa | G05.2, #6 y máquina con GPU | Instalar limpio y sin red, recorrer plaza–calle Madrid, guardar, recargar, cerrar. ZIP, SHA, captura y medición identificada | #7 · 3 · v0.3.0 |
| G07 · Fachadas del Centro | Pending | Corregir Hospitalillo y tramo w407180861, validar otros tres hitos | Referencias actuales y permisos | Contrastar VR-0001 y VR-0002 o sustitutos fiables. Recrear solo celdas afectadas y revisar colisión, materiales e informe antes/después | #5 · 2 y v0.4.0 |
| G08 · Conducción | Pending | Un turismo original en tramo de doble sentido | G06 y física compatible | Subir, acelerar, frenar, retroceder, iluminar, colisionar y bajar sin perder estado. Recorrido grabado y tiempos de cuadro | v0.5.0 |
| G09 · Tráfico | Pending | Simular cruce y glorieta españoles de una zona | G08 y carriles contrastados | Semilla fija, sentido y prioridad, paso peatonal, ciclos sin solapes. Grafo y trazas de simulación | v0.6.0 |
| G10 · Peatones | Pending | Población ficticia en una acera y un cruce | G06 y navegación | Rutas y reacciones a vehículos sin atravesar fachadas. Escenario automatizado y recuentos por distancia | v0.6.0 |
| G11 · Entorno urbano | Pending | Ciclo de luz, clima y horarios coherentes | G09, G10 y fuentes de clima | Acelerar un día completo y guardar. Comparar aperturas, iluminación, densidad y costes. Capturas y perfil | v0.6.x |
| G12 · Segunda región | Pending | Incorporar una zona vecina por configuración y conservar partidas | Límites administrativos, G05.2 y escala | Recorrer borde sin saltos ni duplicados, reinstalar un solo paquete. Informe comparativo y manifiesto por barrio | v0.7.0 |
| G13 · Interior | Pending | Un local ficticio accesible bajo demanda | G06, G07 y recursos autorizados | Entrar, usar, salir y recargar sin duplicar actores ni filtrar memoria. Nivel y prueba de streaming | v0.8.0 |
| G14 · Actividad | Pending | Misión original de transporte definida en datos | G08 y persistencia versionada | Cumplir, abandonar, reintentar, migrar partida y comprobar recompensa única. Datos y pruebas de estados | v0.9.0 |
| G15 · Rendimiento | Pending | Presupuesto de cuadro y memoria de una ruta fija | GPU representativa y paquete funcional | Medir perfiles a 1080p antes y después, FPS y percentiles, RAM y VRAM, población y carga. Publicar logs reproducibles | beta |
| G16 · Distribución del juego | Pending | Publicar paquete base y región con compatibilidad comprobada | G06, G15, licencia, costes y criterios completos | Actualizar, interrumpir, recuperar, detectar corrupción y jugar sin red. Manifiesto, firmas si disponibles, SHA y release descargada | v1.0.0 |

## Contrato de G05.1

G05.1 · Cerrar el piloto técnico de Getafe Centro en ridgarou/gta-getafe-v2. Recuperar sin pérdidas el trabajo de feature/paseo-centro, consolidar la especificación, Goals, solicitudes visuales y checkpoints recuperables, integrar por PR y CI el paseo sin conexión sobre el GLB de 1 km² de World Builder y publicar una versión técnica verificable de la región y el visor. Se completa al demostrar integridad de las entradas, malla y descargas con SHA-256, cinco paradas recorribles, movimiento y guardado, pruebas y Actions aprobadas, avisos de licencia, instrucciones y capturas reales enlazadas, estado e incidencias al día y siguiente Goal identificado. Depende de la caché OSM/MDT05 verificada, Python, Node y permisos GitHub. Solo infraestructura pública gratuita, sin publicar Catastro, fotos ni motor, sin atribuir pruebas a Unreal ni afirmar que se ha compilado para Windows. Bloqueo si faltan derechos, datos, permisos o infraestructura imprescindibles y se agotan alternativas autorizadas. Seguir con tareas independientes si ocurre.

La validación del juego en Unreal pertenece a G05.2 y G06. G01 se completó como tarea de apoyo dentro de G05.1. El hilo ejecuta un solo objetivo nativo a la vez.
