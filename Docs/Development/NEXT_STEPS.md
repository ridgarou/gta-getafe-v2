# Continuación de G05.1

1. Abrir la [última entrada de estado](PROJECT_STATUS.md). Consultar `git status -sb`, `git worktree list`, `git branch -vv` y `python Scripts/checkpoint.py --github --verify`. Con una copia nueva instalar las dependencias de [PILOT](../Mapping/PILOT.md). Si gh no está autenticado, contrastar las consultas desconocidas con el complemento. Verificar el Goal nativo disponible y las PR abiertas antes de cambiar de rama.
2. Terminar y validar la documentación de recuperación en `feature/continuidad`. Ejecutar `python Scripts/checkpoint.py --check`, `python -m unittest discover`, Ruff y `npm test --prefix Viewer`. Integrar por PR verde a develop. Revalidar los enlaces después del merge.
3. Preparar Asset Manager, paquete de región, visor y pruebas de instalación en Tools. Comprobar procedencia, versión, créditos, archivos y SHA-256. Excluir las fuentes de estudio, ficheros personales, originales fotográficos y material de Epic. Revisar la distribución sin conexión. Validar HTML a través de file en la PR a main.
4. Si todo pasa, publicar v0.1.0-alpha.1 desde el SHA integrado y volver a descargar los archivos. Confrontar hashes, abrir paquetes y registrar evidencias, issues, changelog y siguiente Goal. Distinguir render, visor y ejecución en UE.

Para CP-003 se conservan resultados válidos de `python -m WorldBuilder download --offline`, `python -m WorldBuilder verify`, `npm run walk --prefix Viewer` y [ensayo sin conexión](../Gameplay/PASEO.md). Usar el último resultado cuando el código, entorno y hashes sigan vigentes.

El titular puede aportar, sin bloquear G05.1, [dos pares de vistas actuales](../Mapping/VISUAL_REFERENCE_REQUESTS.md). La validación en Unreal exige instalación autorizada y máquina compatible. La decisión de licencia propia se reserva al titular. No registrar runners públicos persistentes ni aceptar acuerdos en su nombre.
