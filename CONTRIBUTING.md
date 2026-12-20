# Contribuir

Consulta el [estado](Docs/Development/PROJECT_STATUS.md), [Goals](GOALS.md) e [issues](https://github.com/ridgarou/gta-getafe-v2/issues). Reutiliza una tarea si ya existe y vincula la PR con Goal, incidencia y criterio de aceptación. Para un cambio acotado crea una rama feature/* o fix/* desde develop. Describe motivación, riesgo, cómo revertir y pruebas ejecutadas. No modificar historia compartida. Las entregas pasan por una segunda PR a main.

## Preparar el entorno

Python 3.12 de 64 bits, Node 24, npm y Git. Activa un entorno virtual con el mecanismo de tu plataforma. En Windows se puede usar directamente `.venv\Scripts\python.exe`. No hace falta Unreal para probar World Builder.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --only-binary=:all: --require-hashes -r WorldBuilder/requirements.txt -r WorldBuilder/tools.txt
npm ci --prefix Viewer --ignore-scripts --no-audit --no-fund
python Scripts/check_repo.py
python Scripts/checkpoint.py --check
ruff check WorldBuilder Scripts Tools Tests Viewer/test
ruff format --check WorldBuilder Scripts Tools Tests Viewer/test
python -m unittest discover -v
npm run check --prefix Viewer
npm test --prefix Viewer
```

[Generar la región](Docs/Mapping/PILOT.md) y [probar el paseo](Docs/Gameplay/PASEO.md). Si se modifica geometría, adjuntar métricas, coordenadas y vista con la misma cámara. Si se trabaja en el motor, identificar versión de UE, VS, SDK, target, mapa, log de Editor, cook y prueba de arranque. Consultar [matriz técnica](Docs/Research/README.md).

El [intérprete de World Builder](WorldBuilder/.python-version) identifica el parche de referencia para pyenv, las pruebas de CI y la resolución de Dependabot. Los demás parches de Python 3.12 se pueden usar en el entorno local. Al actualizar la referencia, comprobar las ruedas de los ficheros `.in` y los hashes de los `.txt`. Mantener separada la instalación de Blender, que emplea su propio entorno CPython 3.13 en Linux.

## Estilo y revisión

- Python con Ruff y 108 columnas. JavaScript ESM formateado con Prettier de Viewer. C++ según convenciones de Unreal. UTF-8, nombres de dominio en inglés, texto de usuario en español localizable y nombres de calles según fuente. SI en el dominio y conversiones de escala solo en el adaptador. No variar semillas implícitamente.
- Preferir cambios pequeños con pruebas de regresión y errores explícitos. Documentar esquema, migración y ADR cuando corresponda. Nunca editar un archivo generado como fuente de verdad. Revisar presupuesto de triángulos, memoria, fronteras y reproducibilidad.
- Acreditar autoría y autorización para contribuir. Una PR no presupone cesión de derechos ni reemplaza la conformidad necesaria para la futura licencia. Identificar terceros, versión, procedencia, licencia, permisos y obligaciones. Un mantenedor debe revisar diffs, código, permisos, dependencias, procedencia y CI del SHA final antes de integrar.
- Para un modelo, indicar unidad, ejes, escala, origen, ID estable, materiales, UV, colisión, LOD, referencias autorizadas y tamaño. Para fotografías seguir el [registro VR](Docs/Mapping/VISUAL_REFERENCE_REQUESTS.md). No adjuntar material personal en público. Se aceptan descripciones originales. Verificar consentimiento de publicación aparte del permiso de consulta.
- No aportar contenidos de otros juegos, fotos extraídas de servicios de mapas, datos privados, instaladores o assets de Epic ni recursos con términos no acreditados. Ver [avisos](THIRD_PARTY_NOTICES.md) y [seguridad](SECURITY.md).
