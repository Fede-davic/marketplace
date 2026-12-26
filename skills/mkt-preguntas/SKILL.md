---
name: mkt-preguntas
description: "Contesta todos los «¿Sigue disponible?» de Marketplace con el precio y los próximos horarios. Deja las ofertas para mkt-mensajes. Usar con «contestá los sigue disponible», «me preguntan si está»."
---

# Preguntas

El que recibe rápido un sí, el precio y cuándo puede venir es el que aparece.

**Herramienta:** `python -I "${CLAUDE_SKILL_DIR}/../mkt-mensajes/market.py"` (abajo, `market.py`). Si `${CLAUDE_SKILL_DIR}` no viene completo, usá `"$HOME/.claude/skills/mkt-mensajes/market.py"` (con `$HOME`, no con `~`). Si `python` no existe, probá `python3` o `py`. Sus paneles salen en inglés: a la persona le contás el resultado en castellano, corto y sin nombres de comandos.

1. `market.py status`. Si falta lugar, horario o precio, cargalo como en el paso 1 de `../mkt-mensajes/SKILL.md`.
2. Leé la bandeja como en su paso 2, pero quedate solo con los que preguntan si está disponible (`available`) o cuánto sale (`price`). Salteá los que ya se contestaron.
3. `market.py plan`, escribí, `check N`, mandá con el automático prendido o con el sí de la persona, `sent N`.
4. `market.py report` y contale el resultado.

La respuesta lleva tres cosas, en este orden: sí (o vendido, o reservado, siempre la verdad) · el precio · dos horarios y el lugar. Termina con «¿Qué te queda mejor?». «Hoy» se dice solo si el plan lo dice.
