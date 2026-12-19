# Continuación de G05.1

1. Abrir la [última entrada de estado](PROJECT_STATUS.md). Consultar `git status -sb`, `git worktree list`, `git branch -vv` y `python Scripts/checkpoint.py --github --verify`. Con una copia nueva instalar las dependencias de [PILOT](../Mapping/PILOT.md). Si gh no está autenticado, contrastar las consultas desconocidas con el complemento. Verificar el Goal nativo disponible y las PR abiertas antes de cambiar de rama.
2. CP-011 confirmó la publicación de fuentes y la apertura directa sin conexión. Comprobar la última revisión de #13 con galería en `bash Scripts/build_pilot.sh` en el runner. Preservar el directorio .world local y sus evidencias. No repetir una preparación de fuentes ya verificada.
3. Tras la integración validar la CI de main y [preparar el borrador](../../Tools/Packaging/README.md) de v0.1.0-alpha.1 desde el SHA integrado. Descargar los archivos del borrador, comprobar modelo, HTML, manifiesto, instrucciones, galería, instalación e inventario. Promover y volver a descargar sin credenciales. Registrar hashes y enlaces, actualizar issues, changelog y siguiente Goal.

Para CP-011 se conservan resultados válidos de `python -m WorldBuilder download --offline`, `python -m WorldBuilder verify`, `npm run walk --prefix Viewer` y [ensayo sin conexión](../Gameplay/PASEO.md). Usar el último resultado cuando el código, entorno y hashes sigan vigentes.

El titular puede aportar, sin bloquear G05.1, [cinco vistas actuales en tres puntos del Centro](../Mapping/VISUAL_REFERENCE_REQUESTS.md). La validación en Unreal exige instalación autorizada y máquina compatible. La decisión de licencia propia se reserva al titular. No registrar runners públicos persistentes ni aceptar acuerdos en su nombre.
