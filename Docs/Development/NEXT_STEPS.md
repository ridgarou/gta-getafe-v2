# Continuación de G05.1

1. Recuperar el último commit de `feature/paseo-centro` en GitHub. Comparar `git status --short --branch`, `git branch -vv`, `git log -5 --oneline` y `gh run list --limit 8` con [el estado](PROJECT_STATUS.md). Preservar el trabajo ajeno.
2. Verificar los datos existentes con `python -m WorldBuilder download --offline` y `python -m WorldBuilder verify` según [PILOT](../Mapping/PILOT.md). Continuar las pruebas del controlador con `npm test --prefix Viewer`, `npm run walk --prefix Viewer` y `python Viewer/test/smoke.py .world/viewer/Getafe-Centro.html`. Añadir `--mobile` y probar `--file` donde se permita. No descargar ni regenerar material válido.
3. Integrar las pruebas de navegación y del visor, consolidar documentación, referencias, gestión y validación de recursos, empaquetar y comprobar la entrega técnica por PR hacia `develop` y luego `main`. El piloto debe funcionar sin red tras la adquisición. Ver [G05.1](../../GOALS.md).
4. La validación en Unreal requiere una instalación autorizada. Mantener el estudio catastral fuera de los paquetes. Los originales fotográficos pendientes no bloquean la geometría provisional.
