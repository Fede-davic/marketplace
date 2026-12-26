---
name: mkt-combo
description: "Junta cosas chicas que compra la misma persona, calcula el precio del combo sin pasar los mínimos y escribe la publicación. Usar con «vendo todo junto», «armá un combo», «tengo muchas cosas chicas»."
---

# Combo

Nadie cruza la ciudad por un cable; por el combo, sí.

**Herramienta:** `python -I "${CLAUDE_SKILL_DIR}/../mkt-mensajes/market.py"` (abajo, `market.py`). Si `${CLAUDE_SKILL_DIR}` no viene completo, usá `"$HOME/.claude/skills/mkt-mensajes/market.py"` (con `$HOME`, no con `~`). Si `python` no existe, probá `python3` o `py`. Sus paneles salen en inglés: a la persona le contás el resultado en castellano, corto y sin nombres de comandos.

1. Juntá por quién compra: consola con sus juegos, ropa de bebé del mismo talle, teclado con mouse. Lo que se vende bien solo no se entierra en un combo.
2. El precio lo da la herramienta (`nombre=precio/mínimo`; el mínimo es opcional): 10 % menos con 2 o 3 cosas, 20 % con 4 a 9, 25 % con 10 o más, nunca abajo de la suma de los mínimos.

```bash
market.py bundle "Combo para la compu" --prices "Teclado=20.000/15.000" "Pad=8.000/6.000" "Auriculares=15.000/11.000"
market.py bundle "Combo para la compu" --items "Teclado" "Pad"     # si ya están cargados
```

3. Escribí la publicación como en `mkt-publicar`: título con qué es y cuántas cosas, primero una foto de todo junto, cada pieza con su estado, «se vende todo junto».
4. Con el sí, repetí el comando con `--add` para guardarlo. Si alguna ya estaba publicada sola, recordale que la baje.
