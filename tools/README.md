# Herramientas de desarrollo

## Inspector NDS (solo lectura)

Requiere Python 3.10+ y no necesita dependencias externas.

```bash
python tools/nds_inspect.py "/ruta/a/tu_juego.nds" --json
```

Muestra identificadores, tamaño, SHA-256 y rangos de las secciones ARM9/ARM7.
No extrae, altera ni publica recursos del juego. Mantén tu ROM fuera del repositorio.
