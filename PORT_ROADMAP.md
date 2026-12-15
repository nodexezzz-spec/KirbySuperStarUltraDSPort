# Hoja de ruta del port nativo

Este repositorio se está preparando como **port nativo**, no como emulador.
El código actual solo inicializa una biblioteca C++ desde Android. Todavía no
ejecuta Kirby ni contiene su menú.

## Componentes que faltan

1. **Formato y datos**: documentación de estructuras y formatos necesarios,
   usando herramientas de inspección de solo lectura y datos aportados legalmente.
2. **Motor 2D**: renderizador, sprites, mapas, capas, cámara y temporización.
3. **Entrada**: mapeo táctil y mandos Android.
4. **Audio**: mezcla y reproducción nativa.
5. **Juego**: reconstrucción independiente de escenas, estados, reglas y flujo
   hasta el menú. La ROM compilada no equivale al código fuente.
6. **Pruebas**: pruebas unitarias del motor y pruebas en dispositivo físico.

## Límite importante

La ROM DS contiene código compilado para el hardware DS. No existe una conversión
automática fiable de esa ROM a un APK nativo. El inspector incluido solo valida
metadatos y límites de secciones; no desensambla ni transforma el juego. Para
reproducir el juego original hace falta una implementación compatible completa
o el código fuente autorizado. No se distribuye la ROM ni contenido extraído.

## Estado de esta base

- [x] Proyecto Android con NDK/CMake.
- [x] Biblioteca C++ cargada por la aplicación.
- [x] Inspector de cabecera NDS de solo lectura.
- [ ] Renderizador y sistema de escenas.
- [ ] Implementación de la lógica del juego.
- [ ] Menú original funcionando.
