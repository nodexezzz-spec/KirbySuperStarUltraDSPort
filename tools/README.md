# Herramientas de desarrollo

## Inspector NDS (solo lectura)

Requiere Python 3.10+ y no necesita dependencias externas.

```bash
python tools/nds_inspect.py "/ruta/a/tu_juego.nds" --json
```

Muestra identificadores, tamaño, SHA-256 y rangos de las secciones ARM9/ARM7.
No extrae, altera ni publica recursos del juego. Mantén tu ROM fuera del repositorio.

## Extracción y auditoría de overlays

Extrae los 157 overlays ARM9 de la ROM local:

```bash
python tools/extract_nds_overlays.py "/ruta/Kirby Super Star Ultra (Europe).nds" --out "./kirby-local/overlays"
```

Después de generar `kirby_arm9.bin` con `prepare_kirby_recomp.py`, audita los candidatos:

```bash
python tools/audit_kirby_overlays.py \
  --recompiler "/ruta/nds_recompile" \
  --overlays "./kirby-local/overlays" \
  --main-arm9 "./kirby-local/kirby_arm9.bin" \
  --out "./kirby-local/overlay-audit"
```

Comprueba las entradas del histograma de instrucciones indefinidas frente a las direcciones de instrucción que realmente aparecen en los bancos C generados:

```bash
python tools/review_overlay_undefined.py \
  --overlays "./kirby-local/overlays" \
  --audit-dir "./kirby-local/overlay-audit" \
  --generated "./kirby-local/overlay-generated" \
  --out "./kirby-local/undefined-review.json"
```

El histograma del compilador enumera valores y cantidades, no direcciones. El revisor busca esos valores en los binarios y comprueba si coinciden con un PC de instrucción emitido en el mismo modo ARM/Thumb. La ausencia de coincidencias es evidencia contra tratarlos como instrucciones decodificadas, pero no demuestra por sí sola que todos los bytes restantes sean datos.

Las referencias de palabras alineadas son candidatos, no símbolos confirmados. Un resultado de auditoría correcto tampoco demuestra que el juego funcione.
