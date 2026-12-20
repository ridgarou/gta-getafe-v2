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

## Prueba pendiente en el editor

- Tras autorizar el equipo y las instalaciones, confirmar licencia y versiones exactas en `Build.version` y los registros de UnrealBuildTool. Usar la versión fijada en [ADR-007](../../Docs/ADR/README.md).
- Registrar commit integrado y SHA-256 del mapa. Mantener el editor, las cachés, los datos personales y las credenciales fuera del repositorio. No ejecutar código de PR externas en el equipo personal.
- Compilar el objetivo Editor del proyecto. Importar dos veces en un mapa de prueba, contar actores, materiales y colisiones. Comprobar ejes, escala, punto de aparición libre, alineación en juntas, contacto y recorrido en el editor. Capturar una vista comparable y un registro saneado por SHA.
- Comprobar licencias antes del empaquetado. Probar BuildCookRun, instalación limpia, inicio, controles, recorrido y guardado sin red para G06. La presencia del editor en el inventario no demuestra ninguno de estos pasos.
