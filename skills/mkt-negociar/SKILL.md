---
name: mkt-negociar
description: "Contesta UNA oferta de un comprador y defiende el precio sin decir el mínimo. Usar con «me ofrece X», «¿último precio?», «te doy la mitad», «¿qué le contesto?». Para varios compradores, mkt-mensajes."
---

# Negociar un chat

Para toda la bandeja está `mkt-mensajes`. Acá se contesta un chat que la persona pega o manda en captura.

**Herramienta:** `python -I "${CLAUDE_SKILL_DIR}/../mkt-mensajes/market.py"` (abajo, `market.py`). Si `${CLAUDE_SKILL_DIR}` no viene completo, usá `"$HOME/.claude/skills/mkt-mensajes/market.py"` (con `$HOME`, no con `~`). Si `python` no existe, probá `python3` o `py`. Sus paneles salen en inglés: a la persona le contás el resultado en castellano, corto y sin nombres de comandos.

1. Corré `market.py status`. Si el producto no está, preguntá precio y mínimo en un mensaje y guardalo con `item`. El mínimo es secreto.
2. Leé el chat entero y anotalo en `~/.claude/marketplace/runs/inbox.json`, con el formato del paso 2 de `../mkt-mensajes/SKILL.md`. Los precios que la persona ya le ofreció van en `my_prices`: sin eso se repite la misma bajada.
3. `market.py plan` dice la jugada y el precio. Escribí la respuesta con ese número.
4. `market.py check 1`. Solo se entrega si da PASS.
5. Entregá **RESPUESTA:** el mensaje listo para copiar, y una línea con el porqué. Cuando la persona diga que lo mandó, `market.py sent 1`.

Cómo negocia: a una oferta baja se le contesta cerca del precio, nunca a mitad de camino; cada bajada es más chica que la anterior; una oferta arriba del mínimo no se acepta enseguida si todavía hay lugar. No se inventan otros compradores ni apuros.
