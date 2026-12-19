# Asset Manager

La [lista revisada](../../Assets/Manifests/getafe-centro.json) declara procedencia, versión, compatibilidad del generador, SHA-256, licencia, modalidad y dependencias de cada entrada del piloto. Los nombres se limitan a recursos conocidos. Se comprueba el orden topológico y se rechazan duplicados, ciclos, rutas inseguras, discrepancias entre fuente y consulta fijada, licencias desconocidas en la entrega y recetas sin referencias.

```bash
python -m Tools.AssetManagement list
python -m Tools.AssetManagement check
python -m Tools.AssetManagement fetch
python -m Tools.AssetManagement fetch --offline --sources RUTA
python -m Tools.AssetManagement fetch --snapshot
python -m Tools.AssetManagement verify
python -m Tools.AssetManagement install
```

`check` comprueba el contrato, recetas, referencias y avisos en un checkout sin GIS. Elige una de las tres formas de `fetch`. La primera reutiliza la caché o descarga solo desde los servicios fijados en World Builder. La segunda carga los dos archivos verificados de una carpeta local. La tercera comprueba la [instantánea](../../WorldData/manifests/getafe-centro.snapshot.json) de la versión técnica de fuentes, descarga solo lo que falte y recupera las dos entradas para CI. El ZIP se conserva en `.world/archives` para posteriores repeticiones con `fetch --snapshot --offline`. Se cotejan su tamaño, SHA-256, inventario, hashes internos, consulta, EPSG y cotas antes de aceptar la cartografía. `verify` exige también esos bytes. La instalación crea recursos por ID y versión y actualiza `.world/installed/active.json` después de comprobar todos los hashes. Puede repetirse sin reescribir los elementos iguales. El generador usa las entradas originales revisadas y la caché, sin obligar a instalar una segunda copia.

| Modalidad | Tratamiento |
|---|---|
| `original` | Producto propio de la lista aprobada. Sin elección de licencia global |
| `redistributable` | Solo combinación explícita de ID, uso, ruta, versión, hash y licencia documentada |
| `compiled-only` | Revisar en entorno autorizado de cooking. Prohibido en entregas independientes |
| `individual` | Descarga individual con su licencia y control local. Sin copia en el repositorio |
| `account` | El titular obtiene acceso, acepta los términos personalmente y hace la instalación local cuando proceda |
| `prohibited` | Rechazo en todas las rutas de publicación |

Para añadir un activo, revisar primero permisos de cada capa y registrar la evidencia. No basta con editar una etiqueta del JSON. La lista positiva de rutas y licencias en código también debe revisarse por PR. Las fotos y los cruces privados no son entradas instalables. [Procedimiento VR](../../Docs/Mapping/VISUAL_REFERENCE_REQUESTS.md). El catálogo visual apunta a observaciones, permite verificar una carencia y vincula modelos a referencias sin incluir las imágenes en el empaquetado. Las medidas del estudio privado no se promocionan al catálogo público.
