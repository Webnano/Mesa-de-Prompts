# Cómo colaborar

1. Crea un fork del repositorio y clona tu copia. Prepara el entorno según el [README](README.md).
2. Crea una rama con un nombre descriptivo, por ejemplo `git switch -c mejora/resumen-ejecutivo`.
3. Haz un cambio pequeño y comprueba el resultado en la aplicación.
4. Ejecuta `python -m unittest discover -s tests` con el entorno virtual activo. Para probar la interfaz, ejecuta `python main.py --smoke-test` desde un escritorio gráfico.
5. Haz un commit, sube la rama y abre un pull request. Describe el cambio, el sistema operativo y las pruebas realizadas.

## Añadir una plantilla

En [catalogo.json](mesa/catalogo.json), duplica una entrada de `templates`, dale un nombre único y cambia los siete valores y ejemplos. El campo de material usa una guía entre corchetes. Comprueba que desaparezca del prompt y que el texto real se incluya al pegarlo.

## Informar un problema

Indica el sistema operativo, versión de Python, pasos, resultado esperado y resultado obtenido. Usa textos de ejemplo en lugar de correos o documentos personales.
