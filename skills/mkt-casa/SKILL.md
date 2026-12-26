---
name: mkt-casa
description: "Mira fotos de un cuarto, un placard o un garage y dice qué se puede vender, a cuánto más o menos, qué juntar y qué regalar. Usar con «¿qué puedo vender?», «mirá lo que tengo», «quiero hacer lugar»."
---

# Qué vender

**Herramienta:** `python -I "${CLAUDE_SKILL_DIR}/../mkt-mensajes/market.py"` (abajo, `market.py`). Si `${CLAUDE_SKILL_DIR}` no viene completo, usá `"$HOME/.claude/skills/mkt-mensajes/market.py"` (con `$HOME`, no con `~`). Si `python` no existe, probá `python3` o `py`. Sus paneles salen en inglés: a la persona le contás el resultado en castellano, corto y sin nombres de comandos.

1. Mirá cada foto y listá solo lo que se ve claro. Marca y modelo si se leen; si no, «parece un…».
2. Poné un rango de precio usado en pesos solo si lo buscaste hoy (Marketplace vendidos, ver `mkt-precio`). De memoria no: los precios en Argentina cambian rápido. Buscá los que parecen valer más, hasta 8, y dejá vacío el resto.
3. Una línea por cosa en `~/.claude/marketplace/runs/casa.txt`, `nombre | desde | hasta | tamaño | nota`, con tamaño `small`, `medium` o `big`:

```
Consola PS4 | 180.000 | 230.000 | small |
Butaca de auto para bebé | | | medium | seguridad
```

   En la nota, «seguridad» para lo que vence o puede fallar (butacas, cascos, cunas) y «no se» si no lo reconocés.
4. `market.py worth ~/.claude/marketplace/runs/casa.txt --room "Garage"` lo ordena: vender solo, juntar en combo, regalar, revisar.
5. Marketplace no permite, entre otras cosas, animales, armas, alcohol, tabaco, remedios ni suplementos: dejalos afuera.
6. Cerrá con las tres para empezar, por qué, y ofrecé hacer las publicaciones con `mkt-publicar`.
