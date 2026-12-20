# Publicación técnica

El [instalador independiente](getafe.py) se distribuye con las [instrucciones](INSTRUCCIONES.md). El empaquetador se ejecuta en una revisión limpia con Python 3.12 y las dependencias de World Builder y del visor. El flujo geográfico de Actions ensaya la construcción e instalación sin permisos de escritura.

1. Completar la [generación](../../Docs/Mapping/PILOT.md), ejecutar `python -m Tools.AssetManagement install` y la [validación del visor](../../Docs/Gameplay/PASEO.md). Guardar el resultado del navegador con `--out .world/shots-final`. Mantener el directorio, visor y pruebas del mismo commit o comprobar sus hashes.
2. Generar con `python -m Tools.Packaging build --output .world/release` y verificar con `python -m Tools.Packaging verify --output .world/release`. El destino debe ser nuevo. Para incluir la galería usa `--gallery`, las dos sesiones del visor de esta edición y los resultados de `bash Tools/Blender/compare.sh` en la misma carpeta de trabajo. Ver el [método](../../Docs/Mapping/FidelityReports/PORTADA.md). Se mantiene el [registro histórico](../../Docs/Mapping/FidelityReports/v0.1.0-alpha.1.json) de la primera versión.
3. Probar `python Tools/Packaging/getafe.py install --dir .world/release --target .world/installed-test` dos veces. Contrastar el GLB extraído con `python -m WorldBuilder verify --folder .world/installed-test/v0.1.0-alpha.3/Getafe-Mapa` y restaurar desde Getafe-Fuentes con download offline. Revisar notas, permisos de distribución y contenido público antes de promover.
4. En main integrado y con GitHub CLI autenticado por el titular, ejecutar las operaciones siguientes por separado. Sin credenciales de escritura en código de PR. La entrega técnica mantiene la marca de versión preliminar y nunca sustituye adjuntos ni etiquetas.

```bash
python -m Tools.Packaging.publish plan
python -m Tools.Packaging.publish stage
python -m Tools.Packaging.publish publish
python -m Tools.Packaging.publish verify
```

`plan` comprueba la integridad del directorio, el SHA local y remoto, la PR correspondiente, sus tres comprobaciones y CI de main. Muestra las notas. `stage` prepara el borrador y carga solo los archivos revisados ausentes. Si se corta, inspeccionar el borrador y repetir stage cuando proceda. Una discrepancia de digest, etiqueta, SHA, estado o nombre detiene el proceso. `publish` exige el mismo borrador con todos los adjuntos y sumas en GitHub. `verify` comprueba el inventario publicado y el destino del tag. Si cambia un fichero ya público, investigar y preparar una nueva versión con trazabilidad.

## Comprobar el mapa de una sesión anterior

`python -m Tools.Packaging check-viewer` comprueba la política del HTML local, el aviso de Three.js y las sumas del GLB, relieve, mapa, hitos y datos de marcha incrustados. Los compara con el manifiesto de la región generada sin abrir el navegador. La opción `--work` permite comprobar un directorio diferente sin mover sus archivos.

`python Scripts/checkpoint.py --verify` incluye esta comprobación cuando encuentra juntos visor y región. Una caché ausente es normal en una copia nueva. Ante un conjunto incompleto o incoherente, conservar los archivos y comprobar las rutas y versiones antes de reconstruir. Con la descarga íntegra en `.world/downloads/<versión>`, el campo `release.cache_comparison` indica si coinciden los manifiestos de entradas y región, el GLB y el visor. Una rama con cambios propios puede dar `distinto` aun siendo coherente. `sin verificar` indica que falta evidencia local.

## Comparación y prueba local

El inventario actual reúne 12 parejas de Blender, 10 capturas de escritorio y 10 de emulación móvil. Se extraen también cinco parejas como PNG descargables por separado. El instalador conserva los inventarios anteriores de forma independiente, incluidas las comprobaciones del borrador alpha.2. El comparador usa alpha.1 como base pública. El manifiesto de la nueva versión registra la subida de las escaleras del teatro y la visita libre a Getafe Central en `checks.north`.

En Linux x86_64 con Python 3.12 y 3.13, desde la raíz y con la región pública, paquetes y HTML generados en `.world`, ejecutar lo siguiente.

```bash
python Viewer/test/smoke.py .world/viewer/Getafe-Centro.html --file --out .world/shots-final
python Viewer/test/smoke.py .world/viewer/Getafe-Centro.html --file --mobile --out .world/shots-final
bash Tools/Blender/compare.sh
python -m Tools.Packaging build --gallery --output .world/release
```

El [script](../Blender/compare.sh) verifica el mapa anterior con el hash de manifiesto fijado, crea un entorno de Python 3.13 separado para Blender 5.2.6 LTS y genera ambas series. El trabajo requiere conexión para descargar las dependencias y la referencia. Conservar todo resultado válido. Para reanudar con una sola serie pendiente, consultar las dos llamadas finales del script y reproducir solo la que falta, con los mismos ajustes. La [lista de hashes](../Blender/requirements.txt) solo abarca las ruedas de CPython 3.13 para Linux x86_64.

Tras el paso de instalación ejecutar `python Viewer/test/compare.py .world/installed-test/v0.1.0-alpha.3/Getafe-Vistas --file`. Se comprueban las 44 vistas, el deslizador táctil y de teclado y los dos anchos. Para diagnóstico local, si el entorno restringe la apertura desde disco, se puede omitir `--file` en los ensayos del navegador. La promoción requiere confirmar la apertura desde disco de ambas sesiones del paseo.

## Preparación con Actions

La [ejecución del piloto](../../.github/workflows/world.yml) y el [borrador](../../.github/workflows/stage.yml) comparten el [script de generación y pruebas](../../Scripts/build_pilot.sh). Para preparar la entrega en GitHub, verificar que main contiene el SHA aprobado y tiene todas sus comprobaciones, y lanzar `gh workflow run stage.yml --ref main -f expected_sha=SHA` usando el SHA completo. Como alternativa de lanzamiento se puede enviar ese SHA integrado, sin reescribir ramas, a `release/v0.1.0-alpha.3`. Elegir solo un camino. El job de preparación no se ejecuta en eventos de PR y no publica el borrador.

Revisar el resultado y cotejar el inventario contra el registro de GitHub. Si la preparación se hizo en el runner, recuperar los adjuntos del borrador en una carpeta nueva con `gh release download v0.1.0-alpha.3 --dir .world/revision3`. Comparar las sumas del registro y verificar el manifiesto con `python -m Tools.Packaging verify --output .world/revision3`. Verificar especialmente la correspondencia del HTML, GLB y vistas. El navegador, Python y la prueba de apertura directa del runner pueden diferir del equipo local. Solo entonces ejecutar `python -m Tools.Packaging.publish publish --dir .world/revision3` en la copia limpia correspondiente a main y comprobar la etiqueta.

## Comprobación pública

Tras publicar, usar `fetch` desde otro directorio con el hash de manifiesto previamente verificado y comprobar la instalación sin red. [release.yml](../../.github/workflows/release.yml) hace una segunda descarga anónima en un runner público estándar desde la etiqueta. No ejecuta binarios o scripts descargados. Registrar los resultados, cambios y hashes en el estado del proyecto.
