# Seguridad

## Comunicar un problema

Usar **Security → Report a vulnerability** en [GitHub](https://github.com/ridgarou/gta-getafe-v2/security) si el canal privado está habilitado. Si no está disponible, pedir al mantenedor un canal privado sin publicar el detalle sensible. Indicar versión, entorno, impacto y reproducción mínima con datos no personales. No publicar secretos, fotos privadas, registros con rutas personales ni paquetes sospechosos. Retirar inmediatamente cualquier token afectado y revisar los usos antes de generar otro. La primera línea de soporte es el último código integrado.

## Riesgos y controles

- Tratar datos descargados y contribuciones como entradas no confiables. Usar TLS, procedencia autorizada, límites de tamaño y SHA-256 fijados. No extraer rutas de archivo sin validarlas. No aceptar enlaces simbólicos en paquetes. Evitar cargar pickles o ejecutar código embebido al importar recursos.
- Instalar dependencias desde el lock revisado, con hashes en Python y `npm ci --ignore-scripts`. Revisar actualizaciones, código y avisos. Los detectores de patrones no garantizan la ausencia de secretos.
- No guardar credenciales, variables de entorno completas, cookies, tokens, DDC, mapas privados, binarios del motor ni archivos de terceros sin licencia. No registrar rutas de máquinas personales. Revisar la diferencia y el inventario antes de publicar.
- GitHub Actions debe usar permisos mínimos, acciones por SHA, checkout sin persistir credenciales, timeout y sin interpolar contenido no confiable como shell. Las PR externas solo en infraestructura pública efímera. Se prohíbe ejecutar código de PR en un contexto privilegiado, usar runners persistentes propios en este repositorio o confiar en un artefacto externo para publicar.
- Mantener la validación del visor sin red. La aplicación no precisa credenciales ni telemetría. La partida local es modificable por el usuario. Comprobar versión, posición y orden de hitos antes de restaurar.
- Publicar desde un SHA verificado y revisado. Verificar los adjuntos tras la descarga. Las sumas protegen la integridad frente a corrupción, por sí solas no autentican al publicador. Ante discrepancias detener el uso, registrar SHA, tag y origen, y preparar una corrección identificable sin sustituir archivos publicados silenciosamente.

Consultar [GitHub Secure use](https://docs.github.com/en/actions/reference/security/secure-use), [infraestructura](Docs/Infrastructure/README.md) y [licencias](Docs/Licensing/README.md).
