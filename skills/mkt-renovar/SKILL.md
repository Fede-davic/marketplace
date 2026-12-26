---
name: mkt-renovar
description: "Mueve lo que no se vende: baja el precio de a poco según un plan, sin pasar el mínimo, renueva la publicación y dice qué cambiar si el problema no es el precio. Usar con «no se vende», «no me escribe nadie», «renovala», «bajá los precios»."
---

# Renovar

**Herramienta:** `python -I "${CLAUDE_SKILL_DIR}/../mkt-mensajes/market.py"` (abajo, `market.py`). Si `${CLAUDE_SKILL_DIR}` no viene completo, usá `"$HOME/.claude/skills/mkt-mensajes/market.py"` (con `$HOME`, no con `~`). Si `python` no existe, probá `python3` o `py`. Sus paneles salen en inglés: a la persona le contás el resultado en castellano, corto y sin nombres de comandos.

1. **El plan, una vez.** Sugerí 10 % cada 7 días, nunca abajo del mínimo: `market.py rule "Bajas de precio" "10% cada 7 días, nunca abajo del mínimo"`. También sirve «2.000 pesos cada 7 días» o «no». Cada producto necesita su fecha: `market.py item "Mouse" --listed 2026-12-20`.
2. **Antes de bajar, mirá qué falla:**
   - Pocas vistas → el título, la categoría o la primera foto (`mkt-publicar`, `mkt-fotos`).
   - Muchas vistas y nadie escribe → la foto o el precio (`mkt-precio`).
   - Escriben y no compran → las respuestas (`mkt-mensajes`).
3. `market.py relist` dice a cuál le toca bajar y a cuánto. Una baja por vez.
4. Con el sí de la persona (o el automático prendido), en `https://www.facebook.com/marketplace/you/selling` abrí la publicación, editá SOLO el precio y guardá. Si Facebook ofrece renovar, renová. Nunca borrar y volver a subir.
5. Mirá que se vea el precio nuevo y recién ahí `market.py relist --done "Mouse"`.
6. Ya en el mínimo: no se baja más. Fotos nuevas, otro título o `mkt-combo`.

Sin Chrome, dale la lista de precios nuevos y que los cambie ella.
