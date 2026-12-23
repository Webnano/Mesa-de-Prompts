# Mesa de prompts 0.7

Aplicación de escritorio en español para preparar prompts, consultar documentos y revisar respuestas. Usa Python y Tkinter en Windows, macOS y Linux. El procesamiento es local. Copia el resultado en el chat de IA que prefieras.

## Descargar para Windows

**[Descargar MesaDePrompts.exe para Windows x64](https://github.com/Webnano/Mesa-de-Prompts/releases/download/v0.7/MesaDePrompts.exe)** · [Ver la versión 0.7](https://github.com/Webnano/Mesa-de-Prompts/releases/tag/v0.7)

Guarda el archivo y ábrelo con doble clic. Incluye Python y el lector de PDF. Requiere Windows de 64 bits con .NET Framework 4.8.

La primera vez, la aplicación prepara sus componentes en `%LOCALAPPDATA%\MesaDePrompts`. Si vuelves a abrirla, se activa la ventana existente.

**[Inicio rápido](#inicio-rápido) · [Código de la interfaz](mesa/ui.py) · [Plantillas](mesa/catalogo.json) · [Cómo colaborar](CONTRIBUTING.md)**

## Inicio rápido

Descarga el código con **Code → Download ZIP** en GitHub o clona el repositorio. Abre la carpeta que contiene `main.py` con VS Code. Con Python 3.13 y Tkinter instalados puedes probar el editor directamente.

| Sistema | Comando |
| --- | --- |
| Windows | `py -3.13 main.py` |
| macOS y Linux | `python3 main.py` |

Para leer PDF, instala también las dependencias como se indica a continuación. El resto de la aplicación utiliza la biblioteca estándar de Python.

## Abrir el proyecto en Visual Studio Code

Extrae el ZIP del código o clona el repositorio. Abre la carpeta que contiene main.py desde Archivo → Abrir carpeta. Instala Python 3.13 con Tcl/Tk y pip. En Debian y Ubuntu también puedes necesitar python3-tk y python3-venv. Comprueba Tk con python -m tkinter o python3 -m tkinter.

Desde Terminal → Nueva terminal en Windows:

    py -3.13 -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe main.py

En macOS y Linux, con Python 3.13 seleccionado:

    python3 -m venv .venv
    .venv/bin/python -m pip install -r requirements.txt
    .venv/bin/python main.py

Después de preparar el entorno, usa Terminal → Ejecutar tarea → Abrir Mesa de prompts. También puedes usar Ctrl+Mayús+B o Cmd+Mayús+B.

## Primera consulta

1. En Preparar mi prompt elige una tarea, un rol y un tono. Reemplaza la guía entre corchetes con tus datos.
2. Para trabajar con un documento, entra en Consultar documentos. Pega un correo o abre DOCX, PDF con texto o TXT. Selecciona una acción. Para traducir indica el idioma de destino.
3. Copia el prompt a tu chat de IA. Pega la respuesta en Revisar la respuesta. Los ajustes marcados se añaden al formulario de la primera pestaña.
4. Guarda el formulario y la revisión como JSON. Exporta la consulta de documentos como TXT si quieres conservarla.

Los documentos admiten hasta 50 MB y 500.000 caracteres. Los PDF escaneados requieren OCR externo. El filtro usa patrones para ocultar correos, RUT y móviles chilenos. Revisa el resultado. Los archivos guardados contienen texto sin cifrar.

## Estructura

| Archivo o carpeta | Función |
| --- | --- |
| main.py | Arranque y activación de la ventana |
| mesa/ui.py | Interfaz de las tres pestañas |
| mesa/core.py | Prompts, lectura de documentos y borradores |
| mesa/catalogo.json | 14 tareas, 12 tonos, roles, ejemplos y 15 acciones |
| mesa/session.py | Control de instancia única por usuario |
| scripts/ | Compilación y lanzador para Windows |
| tests/ | Pruebas automatizadas |
| .vscode/ | Tareas de desarrollo |
| .github/workflows/ | Pruebas en tres sistemas y compilación para Windows |

Para personalizar una plantilla edita sus siete valores en mesa/catalogo.json. El orden es objetivo, contexto, tono, formato, restricciones, revisión y material. Los ejemplos siguen el orden visual. Conserva el nombre de cada tarea para reconocer borradores anteriores.

## Probar y compilar

Usa la tarea Ejecutar pruebas o estas órdenes con el entorno virtual activo. La segunda necesita escritorio gráfico.

    python -m unittest discover -s tests
    python main.py --smoke-test

Para construir el EXE usa Windows, CPython 3.13 x64 completo con Tcl/Tk y el compilador de .NET Framework 4.8. Selecciona Compilar EXE en Windows en las tareas de VS Code o ejecuta:

    .\.venv\Scripts\python.exe scripts/build_windows.py
    .\dist\MesaDePrompts.exe --smoke-test

El resultado queda en dist/MesaDePrompts.exe. El paquete incluye los avisos de Python, Tcl/Tk y pypdf.


## Colaboración

Consulta [CONTRIBUTING.md](CONTRIBUTING.md) para modificar plantillas, probar el código y proponer cambios. Las pruebas automáticas se definen en [GitHub Actions](.github/workflows/pruebas.yml).
