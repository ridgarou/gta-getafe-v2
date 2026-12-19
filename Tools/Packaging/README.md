# Publicación técnica

El [instalador independiente](getafe.py) se distribuye con las [instrucciones](INSTRUCCIONES.md). El empaquetador se ejecuta en una revisión limpia con Python 3.12 y las dependencias de World Builder y del visor. El flujo geográfico de Actions ensaya la construcción e instalación sin permisos de escritura.

1. Completar la [generación](../../Docs/Mapping/PILOT.md), ejecutar `python -m Tools.AssetManagement install` y la [validación del visor](../../Docs/Gameplay/PASEO.md). Guardar el resultado del navegador con `--out .world/shots-final`. Mantener el directorio, visor y pruebas del mismo commit o comprobar sus hashes.
2. Generar con `python -m Tools.Packaging build --output .world/release` y verificar con `python -m Tools.Packaging verify --output .world/release`. El destino debe ser nuevo. Para incluir la galería de esta edición usar además `--gallery`, las dos pruebas de navegador del registro, las ocho vistas de `.world/gallery` y los dos renders históricos preservados en `.world/renders-release`. Se cotejan individualmente con el [registro revisado](../../Docs/Mapping/FidelityReports/v0.1.0-alpha.1.json). No reemplazar registros históricos para que pase una reconstrucción diferente.
3. Probar `python Tools/Packaging/getafe.py install --dir .world/release --target .world/installed-test` dos veces. Contrastar el GLB extraído con `python -m WorldBuilder verify --folder .world/installed-test/v0.1.0-alpha.1/Getafe-Mapa` y restaurar desde Getafe-Fuentes con download offline. Revisar notas, permisos de distribución y contenido público antes de promover.
4. En main integrado y con GitHub CLI autenticado por el titular, ejecutar las operaciones siguientes por separado. Sin credenciales de escritura en código de PR. La entrega técnica mantiene la marca de versión preliminar y nunca sustituye adjuntos ni etiquetas.

```bash
python -m Tools.Packaging.publish plan
python -m Tools.Packaging.publish stage
python -m Tools.Packaging.publish publish
python -m Tools.Packaging.publish verify
```

`plan` comprueba la integridad del directorio, el SHA local y remoto, la PR correspondiente, sus tres comprobaciones y CI de main. Muestra las notas. `stage` prepara el borrador y carga solo los archivos revisados ausentes. Si se corta, inspeccionar el borrador y repetir stage cuando proceda. Una discrepancia de digest, etiqueta, SHA, estado o nombre detiene el proceso. `publish` exige el mismo borrador con todos los adjuntos y sumas en GitHub. `verify` comprueba el inventario publicado y el destino del tag. Si cambia un fichero ya público, investigar y preparar una nueva versión con trazabilidad.

Tras publicar, usar `fetch` desde otro directorio con el hash de manifiesto previamente verificado y comprobar la instalación sin red. [release.yml](../../.github/workflows/release.yml) hace una segunda descarga anónima en un runner público estándar desde la etiqueta. No ejecuta binarios o scripts descargados. Registrar los resultados, cambios y hashes en el estado del proyecto.
