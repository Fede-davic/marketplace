---
name: mkt-ofertas
description: "Compara todas las ofertas por un producto y dice a quién venderle. Usar con «tengo varias ofertas», «¿quién ofrece más?», «¿a quién le digo que sí?»."
---

# Ofertas

**Herramienta:** `python -I "${CLAUDE_SKILL_DIR}/../mkt-mensajes/market.py"` (abajo, `market.py`). Si `${CLAUDE_SKILL_DIR}` no viene completo, usá `"$HOME/.claude/skills/mkt-mensajes/market.py"` (con `$HOME`, no con `~`). Si `python` no existe, probá `python3` o `py`. Sus paneles salen en inglés: a la persona le contás el resultado en castellano, corto y sin nombres de comandos.

1. Si los chats no se leyeron hoy, leelos como en el paso 2 de `../mkt-mensajes/SKILL.md` y corré `market.py plan`: con varias ofertas por lo mismo elige la mejor y al resto lo deja en espera hasta que esa persona confirme. Si después alguien ofrece más, da ASK: decide la persona.
2. `market.py deals` muestra cada comprador y en qué quedó.
3. Mostrá una tabla corta: comprador · oferta · cuándo puede · cómo paga. Primero sacá las que marcó `mkt-estafas`.
4. Recomendá UNO. Gana el que más ofrece y puede venir en los horarios de la persona. Si la diferencia es mínima, el que viene antes.
5. Con el sí de la persona, seguí con `mkt-entrega`. A los demás se les dice la verdad («ya quedó con otra persona, si se cae te aviso») recién cuando hay entrega acordada.
