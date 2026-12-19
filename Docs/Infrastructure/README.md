# Infraestructura a coste objetivo de 0 €

Revisión de documentación oficial del 19 de diciembre de 2026 para un **repositorio público en GitHub Free**. Las tarifas pueden cambiar. Volver a consultar los enlaces y los límites efectivos antes de habilitar una forma de consumo nueva. No se han contratado servicios ni activado ampliaciones o beneficios educativos. El saldo y los métodos de pago de la cuenta no son visibles desde este proyecto.

## Límites y uso

| Recurso | Condición documentada | Decisión y consumo observable |
|---|---|---|
| [Actions](https://docs.github.com/en/billing/concepts/product-billing/github-actions) | Los runners estándar hospedados son gratuitos para repos públicos. Free muestra 12 USD mensuales de cómputo incluido para usos sujetos a cuota. Los runners grandes se cobran incluso en público | Solo ubuntu-24.04 estándar. Revisar la duración real y el resultado en [Actions](https://github.com/ridgarou/gta-getafe-v2/actions). Sin gasto autorizado para infraestructura privada |
| [Máquinas](https://docs.github.com/en/actions/reference/runners/github-hosted-runners) y [límites](https://docs.github.com/en/actions/reference/limits) | Linux y Windows x64 públicos estándar de 4 vCPU, 16 GB de RAM y 14 GB de SSD. Máximo de seis horas por job hospedado | CI corta, límites de tiempo explícitos. El espacio de trabajo no equivale al tamaño total del disco. No asumir GPU o motor instalado |
| Artefactos y caché de Actions | Free incluye 500 MB de almacenamiento compartido con Packages, prorrateado por tiempo. La caché tiene 10 GB independientes por repositorio y posible exceso facturable si se amplía | Cero artefactos en la recuperación de CP-003. Sin caché de Actions configurada. Evitar cargar GIS, DDC, dependencias y renders. Si se precisa diagnóstico temporal, limitar tamaño y retención a un día y comprobar cuota antes |
| [Git LFS](https://docs.github.com/en/billing/concepts/product-billing/git-lfs) | Free incluye 10 GiB de almacenamiento y 10 GiB de descarga mensual. [Tamaño máximo publicado](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-git-large-file-storage) de 2 GB por archivo en Free. Historial y descargas de CI pueden consumir cuota | No se requiere LFS. No se han añadido punteros. La única referencia de regresión visual en Git ocupa 25.973.640 bytes entre 22 vistas. Se limita el conjunto a 25 MiB, con un control por archivo y SHA. Las siguientes comparaciones irán a Releases. Una sustitución binaria cuesta otra versión entera. Solicitar aprobación si se prevé cargo |
| [Releases](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases) | Hasta 1.000 adjuntos por versión. Cada archivo **menor** de 2 GiB. La guía no señala tope agregado de tamaño o ancho de banda | Entregas propias asociadas a versiones verificadas. No usar como espejo masivo ni asumir una capacidad contractual ilimitada. Separar regiones y texturas antes de llegar al límite |

## Controles de cuenta que debe comprobar el titular

1. Abrir **Settings → Billing & licensing → Usage** en la cuenta propietaria. Confirmar plan ordinario, producto, repositorio, almacenamiento, transferencia y exceso acumulado. Si la interfaz ofrece **Metered usage**, revisar el desglose por SKU. No vincular un método de pago por este proyecto.
2. En **Budgets and alerts** revisar presupuestos solapados. Para Actions, almacenamiento adicional de cachés, Packages y Git LFS crear límites de 0 USD, por producto o SKU si la interfaz los admite. Marcar **Stop usage when budget limit is reached** donde esté disponible. Confirmar el alcance de cuenta antes de tocar otros repositorios y activar alertas. Si no hay límite duro de cero, mantener desactivadas las ampliaciones y evitar el recurso facturable. [Guía de presupuestos](https://docs.github.com/en/billing/how-tos/set-up-budgets).
3. En **Settings → Actions → General** revisar permisos de lectura por defecto, aprobación de colaboradores externos, versión de las acciones permitidas, retención mínima y uso de caché dentro de cuota. No habilitar aprobación de PR por workflows. Una alerta no garantiza el corte de gasto.

## Integración y permisos

`feature/*` y `fix/*` nacen en develop. La PR de integración necesita los checks del último SHA y revisión de diferencias. Preparar versiones mediante PR a main, opcionalmente desde release/*. Mantener commits de integración para preservar evidencias. No usar force push ni sobreescribir cambios del titular. Usar PR de sincronización si main incorpora un cambio exclusivo.

- [ci.yml](../../.github/workflows/ci.yml) consolida validaciones de almacenamiento, integridad, estilo, código y tests en PR a develop y main y al integrar en main. El check **Integridad y pruebas** debe existir incluso al cambiar solo documentación.
- La [preparación de fuentes](https://github.com/ridgarou/gta-getafe-v2/actions/runs/50516453761) validó la pareja de entradas antes de subirla al borrador de [fuentes-centro-v1.0.0](https://github.com/ridgarou/gta-getafe-v2/releases/tag/fuentes-centro-v1.0.0). La [plantilla usada](../../Tools/Packaging/templates/sources.yml.example) se conserva fuera de workflows después de completar la preparación. Para otra edición hay que revisar permisos, límites e inventario en otra PR.
- [stage.yml](../../.github/workflows/stage.yml) prepara solo el borrador técnico de una revisión integrada. Se activa manualmente desde main con su SHA, o al enviar deliberadamente ese mismo commit a la rama de entrega indicada en el flujo. Comprueba el SHA contra main antes del checkout y otra vez antes de la carga. Las PR tienen lectura. Solo el job de preparación de borrador recibe escritura en contenido, al amparo de las condiciones de entrega. Las credenciales de git no se guardan en la copia de trabajo. Ver [controles](../../Tools/Packaging/README.md).
- [world.yml](../../.github/workflows/world.yml) se ejecuta en PR que afectan al piloto en main o por solicitud manual. Agrupa adquisición, informes, generación, validación independiente y ensayo del visor para evitar mover grandes artefactos entre jobs.
- [security.yml](../../.github/workflows/security.yml) revisa con [audit.py](../../Scripts/audit.py) las versiones exactas de los tres ficheros de dependencias Python cuando cambian los ficheros de control. Verifica cada hash en PyPI y falla si faltan metadatos, hay distribuciones retiradas o avisos vigentes. Comprueba el lock completo de npm con umbral moderado. El grafo de dependencias de GitHub respondió 403 en la [ejecución inicial](https://github.com/ridgarou/gta-getafe-v2/actions/runs/50487932060). Las verificaciones de los proveedores funcionan con lectura del repositorio.
- [Publicación desde main](../../Tools/Packaging/README.md) con comprobaciones del borrador y [validación de la descarga](../../.github/workflows/release.yml) desde la etiqueta sin permisos de escritura en Actions.
- Dependabot revisa Actions, Python y npm. Acciones por SHA, checkout sin credenciales persistidas, wheels con hashes, lock de npm y scripts de instalación desactivados. Revisar también [SECURITY](../../SECURITY.md).
- Las llamadas de administración de reglas y permisos de Actions respondieron HTTP 403. La consulta de rulesets no devolvió reglas. **No se ha verificado protección efectiva**. Hasta disponer de ese permiso, respetar el flujo de PR y comprobar todos los resultados antes de cada merge.

El titular puede inspeccionar [branches.json](branches.json) y aplicar una vez la regla en [Settings → Rules → Rulesets](https://github.com/ridgarou/gta-getafe-v2/settings/rules) o con el siguiente procedimiento desde una copia verificada y una sesión administrativa. Si ya hay regla equivalente, compararla antes de modificar nada. Obliga a PR, resolución de conversaciones, CI vigente y actualización respecto a la base, bloquea borrado y reescritura. Permite trabajo de un solo mantenedor sin exigir que se apruebe a sí mismo.

```bash
gh api repos/ridgarou/gta-getafe-v2/rulesets
gh api -X POST repos/ridgarou/gta-getafe-v2/rulesets --input Docs/Infrastructure/branches.json
gh api repos/ridgarou/gta-getafe-v2/rules/branches/main
gh api repos/ridgarou/gta-getafe-v2/rules/branches/develop
```

## Unreal y alternativa privada

La distribución binaria del motor, SDK, DDC, proyecto y cooking exceden razonablemente el espacio de un runner estándar. No se dispone de una prueba de compilación del motor en esas máquinas y su uso exigiría resolver licencias y autenticación. Reservar runners gratuitos para pruebas portátiles. Mantener el benchmark gráfico fuera de una VM sin GPU representativa.

Si el titular autoriza una infraestructura adicional, usar un repositorio privado de compilación y una máquina Windows aislada con cuenta sin privilegios, SDK y motor instalados por el titular. Restringir el acceso a mantenimiento, red segmentada, credenciales temporales de lectura, disco de trabajo desechable y sin secretos del ordenador personal. Registrar el runner únicamente en ese ámbito privado y preferir ejecución efímera. Revisión humana del SHA integrado antes de copiar código o dependencias. Sin PR ni descargas ejecutables de forks, sin disparadores públicos ni exposición de credenciales de Epic, firma o publicación.

El proceso debe verificar SHA y manifiestos, compilar el editor, importar, validar, ejecutar Automation, BuildCookRun, probar instalación limpia, medir, revisar licencias y transferir únicamente los paquetes autorizados a quien publica. Desregistrar el runner, borrar el área temporal y revisar logs al terminar. Publicar con credencial distinta y permisos mínimos desde un proceso de confianza. No está provisionado. Si hay costes de electricidad, hardware o licencias adicionales, requieren evaluación del titular.
