# Preparar una prueba local de Getafe en Unreal

La primera prueba de [G05.2](../../GOALS.md) se limita a la plaza de la Constitución y calle Madrid. Se busca validar tamaño, orientación, contacto con el suelo y una segunda importación sin duplicados. El paseo en Windows con instalación limpia se mide después en G06. El visor HTML y la escena GLB de G05.1 ya funcionan sin instalar Unreal.

## Equipo Windows

El camino más corto usa el editor estable precompilado del Epic Games Launcher y un compilador C++ para el módulo del proyecto. Compilar Unreal Engine desde sus fuentes es una tarea distinta. Reservarla para una dependencia que lo justifique. El diagnóstico no requiere el motor.

1. Consultar el [hardware recomendado por Epic](https://dev.epicgames.com/documentation/en-us/unreal-engine/hardware-and-software-specifications-for-unreal-engine) y la [matriz del compilador](../../Docs/Research/README.md). Para el editor se recomiendan 32 GB de RAM y 8 GB de memoria gráfica dedicada. La VRAM importa al cargar la escena y ejecutar el paquete. El compilado C++ consume sobre todo CPU, RAM y espacio temporal.
2. En **Administrador de tareas → Rendimiento** comprobar los adaptadores gráficos, la memoria **dedicada** de la GPU elegida y el tipo de la unidad. En un portátil con dos GPU, la integrada y la dedicada pueden diferir mucho. Verificar los GB libres en **Este equipo**. Comparar el espacio previsto que muestran los instaladores con los datos del disco. Reservar margen para las cachés de materiales, intermediarios y el paquete. Medir su uso en el piloto antes de ampliar el mapa.
3. En una copia local revisada, abrir PowerShell de 64 bits en la raíz y leer [Check-GetafeHost.ps1](Check-GetafeHost.ps1) antes de ejecutarlo como usuario normal. Si la directiva del equipo impide ejecutarlo, conservar la directiva y usar las comprobaciones manuales.

```powershell
Get-FileHash .\Tools\Unreal\Check-GetafeHost.ps1 -Algorithm SHA256
.\Tools\Unreal\Check-GetafeHost.ps1
```

Para una instalación fuera de la ruta habitual, indicar la carpeta que contiene `Engine`. Este ejemplo solo cambia la búsqueda en la sesión actual.

```powershell
.\Tools\Unreal\Check-GetafeHost.ps1 -EditorRoot 'D:\Epic\UE_5.9' -Json
```

El script de solo lectura consulta las clases locales de Windows y las carpetas estándar de UE 5, Visual Studio y Windows Kits. Comprueba los archivos de Editor, Build, UAT, MSVC para x64 y las cabeceras y biblioteca de Windows. No ejecuta binarios detectados, inicia sesiones, instala, transmite el resultado ni lo guarda. Una lista vacía o `null` deja la comprobación pendiente, por ejemplo si se usa una ruta personalizada. La capacidad `AdapterRAM` de WMI puede truncarse en GPU modernas y se omite. La prueba en el runner hospedado [comprueba el script](../../Tests/Windows/Test-GetafeHost.ps1) en un Windows distinto del equipo de destino.

Para comentar el resultado basta con el modelo de GPU, su memoria dedicada, el espacio libre y las versiones detectadas. Omitir rutas, capturas del escritorio, cuentas, identificadores, claves y credenciales. Mantener el equipo personal fuera de GitHub Actions. Una prueba local, iniciada por el titular sobre una revisión examinada, es independiente de la [alternativa de infraestructura privada](../../Docs/Infrastructure/README.md).

## Lote de intercambio de Getafe Centro

Partir de la región pública descomprimida en `.world/output/getafe-centro` o indicar la carpeta `Getafe-Mapa` de la instalación con `--map`. Usar [las herramientas fijadas de World Builder](../../CONTRIBUTING.md). La comprobación coteja los diez archivos de la región, el manifiesto interior de alpha.3, el código, los créditos y las dos fuentes. Una caché privada, una exportación parcial y una revisión distinta se rechazan.

```bash
python -m Tools.Unreal prepare
python -m Tools.Unreal verify
node Tools/Unreal/check_walk.mjs
```

`prepare` crea `.world/interop/centro` con un plan JSON, un GLB y una rejilla por celda y los avisos. Repetir el comando verifica los bytes existentes sin modificarlos. Una diferencia, un enlace o un archivo añadido abortan la operación. Para otra revisión escoger un destino nuevo bajo `.world` con `--output`. `verify` exige el directorio ya creado. Ninguno genera archivos de Unreal. La prueba Node admite las carpetas del lote y del mapa como argumentos posicionales, en ese orden.

El eje de selección une la aparición y los puntos del visor en plaza, calle Madrid y Hospitalillo, con un margen de 25 m. Se incluyen celdas completas de 100 m que cortan esa franja. El límite identifica la celda responsable de cada edificio, sin cortar sus voladizos. Las capas `buildings`, `details` y `ground` mantienen nombres estables, materiales por nombre, colores de vértice, UV, texturas, índices y normales. Cada GLB se puede revisar por separado con `node Viewer/validate.mjs <celda.glb>`. Contraste independiente con el entorno de [Blender fijado](../Blender/requirements.txt) y la escena completa, usando un proceso nuevo de Blender sin trabajo abierto.

```bash
python Tools/Blender/check_cells.py -- .world/output/getafe-centro/scene.glb .world/interop/centro
```

### Del GLB a posiciones de control

Los vértices están en metros respecto al centro horizontal de la celda. La cota cero sigue siendo la de la región. Aplicar [D01](../../Docs/Mapping/PILOT.md) una vez. Para posición cruda glTF `(x,y,z)`, la posición mundial es `location_cm + 100 × (−z,x,y)`. La normal usa la misma permutación sin traslación ni escala. La reflexión cambia el sentido de las caras. Si el importador ya cambió las convenciones, contrastar sus resultados antes de aplicar otra transformación. Verificar los dos ejes horizontales y la dirección vertical. Un visor con caras a doble lado puede ocultar un error de orientación.

La rejilla de paso conserva muestras de 50 cm en 200 filas de norte a sur y 200 columnas de oeste a este. Cada byte cero bloquea el paso. La comparación recompone las celdas y recorre el tramo con el controlador JavaScript. Esta referencia es bidimensional. La colisión tridimensional debe crearse y ensayarse en el motor.

`feet_cm` apunta al suelo real de la malla, obtenido por intersección vertical con las caras ascendentes de `ground`. Difiere de la altura interpolada del MDT. La cápsula se sitúa con su base en ese apoyo y debe comprobarse contra la colisión del motor. El tercer número de `route.spawn` es un rumbo en radianes. El plan lo pasa a grados como `yaw_deg`.

| Control | X norte cm | Y este cm | Z apoyo cm | Z terreno cm |
|---|---:|---:|---:|---:|
| Aparición | −10350 | 650 | −200,7737 | −205,25 |
| Plaza | −9600 | −1300 | −193,5114 | −188 |
| Calle Madrid | −4100 | 4100 | −200 | −194 |
| Hospitalillo | 520 | 10380 | −100 | −100 |

## Prueba portable del código C++

[GetafeCell.h](../../Game/Source/Getafe/Geo/GetafeCell.h) contiene la transformación entre coordenadas y la lectura del coste de paso. Distingue entre una celda bloqueada y una posición sin datos. [CellTest.cpp](../../Tests/Native/CellTest.cpp) comprueba las direcciones, el retorno a coordenadas locales, las esquinas compartidas y los 40.000 centros de una celda sintética. Se compila como programa independiente de C++20 en Linux y en el Windows hospedado. El código no enlaza con las bibliotecas de Epic.

```bash
g++ -std=c++20 -Wall -Wextra -Wpedantic -Werror -O2 -IGame/Source Tests/Native/CellTest.cpp -o .world/check-cell
.world/check-cell
```

### Repetir la prueba sobre el mapa publicado

La [prueba de intercambio](../../Scripts/check_exchange.py) ejecuta dos preparaciones y una verificación. Coteja el SHA-256 de `plan.json`, que incluye las sumas de cada celda, comprueba los siete GLB con el validador de Khronos y relaciona cada posición del visor con el coste de paso y la celda correspondiente en [C++20](../../Tests/Native/WalkTest.cpp). La entrada del programa procede de [check_walk.mjs](check_walk.mjs). No se descarga código para su ejecución.

En Linux, con las dependencias de [CONTRIBUTING](../../CONTRIBUTING.md) y un mapa local ya generado, ejecutar desde la raíz del proyecto.

```bash
mkdir -p .world
g++ -std=c++20 -Wall -Wextra -Wpedantic -Werror -O2 -IGame/Source Tests/Native/WalkTest.cpp -o .world/WalkTest
python Scripts/check_exchange.py --native .world/WalkTest
```

En una consola de desarrollo x64 de Visual Studio con las mismas dependencias, sobre un checkout revisado y con permiso para compilar en ese equipo, el equivalente es el siguiente.

```bat
if not exist .world mkdir .world
cl /std:c++20 /utf-8 /EHsc /permissive- /W4 /WX /IGame\Source Tests\Native\WalkTest.cpp /Fo.world\WalkTest.obj /Fe:.world\WalkTest.exe
python Scripts\check_exchange.py --native .world\WalkTest.exe
```

- Sin argumentos de origen usa la exportación local. Para una instalación existente, añadir `--map <ruta-a-Getafe-Mapa>`. Ambas alternativas funcionan sin red.
- Con `--download` obtiene los datos de alpha.3 en `.world/interop` mediante el instalador del repositorio, con la suma del manifiesto fijada. No modifica la caché de descargas completas de los checkpoints. No mezclar revisiones en el mismo lote.
- En Linux, `--blender-python <ruta-al-intérprete>` añade la carga independiente de los modelos y cuatro comprobaciones de apoyo en un proceso aparte. Requiere el entorno CPython 3.13 con las [versiones fijadas](../Blender/requirements.txt).

La ruta mide 195,89 m y registra 4.236 posiciones de simulación. También se ensayan los 280.000 centros de la rejilla y 378 consultas en el centro, esquinas y bordes, con desplazamientos de 1 mm a ambos lados. Se exige un único propietario dentro del lote y ausencia de muestra fuera. El lector debe rechazar un coste erróneo, un último control ausente o datos sobrantes. El movimiento se calcula en el visor. La prueba C++ comprueba la lectura en cada posición. La colisión física del motor requiere la siguiente fase.

## Prueba pendiente en el editor

- Tras autorizar el equipo y las instalaciones, confirmar licencia y versiones exactas en `Build.version` y los registros de UnrealBuildTool. Usar la versión fijada en [ADR-007](../../Docs/ADR/README.md).
- Registrar commit integrado y SHA-256 del mapa. Mantener el editor, las cachés, los datos personales y las credenciales fuera del repositorio. No ejecutar código de PR externas en el equipo personal.
- Compilar el objetivo Editor del proyecto. Importar dos veces en un mapa de prueba, contar actores, materiales y colisiones. Comprobar ejes, escala, punto de aparición libre, alineación en juntas, contacto y recorrido en el editor. Capturar una vista comparable y un registro saneado por SHA.
- Comprobar licencias antes del empaquetado. Probar BuildCookRun, instalación limpia, inicio, controles, recorrido y guardado sin red para G06. La presencia del editor en el inventario no demuestra ninguno de estos pasos.
