# Política de Seguridad

## Versiones Soportadas

| Versión | Soporte |
| ------- | ------- |
| 0.1.x   | :white_check_mark: Soportada |

## Reporte de Vulnerabilidades

**Por favor, NO reportes vulnerabilidades de seguridad como Issues públicos de GitHub.**

Si descubres una vulnerabilidad de seguridad en Argos, te pedimos que la reportes de forma responsable.

### Cómo Reportar

1. **Abre un Issue privado** usando la opción "Report a security vulnerability" en la pestaña Security de GitHub (si está disponible).
2. **O bien**, envía los detalles directamente al mantenedor a través de los canales de contacto del repositorio.

### Qué Incluir en tu Reporte

- Descripción de la vulnerabilidad
- Pasos para reproducirla
- Impacto potencial
- Versión de Argos afectada
- Cualquier mitigación temporal que hayas identificado

### Tiempo de Respuesta

- Confirmaremos la recepción de tu reporte en un plazo de **72 horas**.
- Proporcionaremos una evaluación inicial en un plazo de **7 días**.
- Trabajaremos contigo para resolver la vulnerabilidad antes de cualquier divulgación pública.

## Notas de Seguridad del Proyecto

- Argos está diseñado para ejecutarse **100% localmente**. Las consultas no se envían a servicios externos por defecto.
- Las APIs opcionales (Exa, Tavily) requieren claves configuradas por el usuario; estas se almacenan en `.env` y **nunca deben ser compartidas ni commiteadas**.
- El archivo `.env` está incluido en `.gitignore` para evitar commits accidentales.
- Todas las fuentes externas se validan contra una whitelist de dominios académicos antes de ser procesadas.

## Agradecimientos

Agradecemos a los investigadores de seguridad que reportan vulnerabilidades de forma responsable.
