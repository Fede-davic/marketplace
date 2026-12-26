---
name: mkt-cuentas
description: "Anota cada venta y muestra cuánto entró, cuánto se ganó, cuánto se bajó del precio y cuánto tardó. Usar con «lo vendí», «anotá la venta», «¿cuánto gané?», «¿cuánto vendí este mes?»."
---

# Cuentas

**Herramienta:** `python -I "${CLAUDE_SKILL_DIR}/../mkt-mensajes/market.py"` (abajo, `market.py`). Si `${CLAUDE_SKILL_DIR}` no viene completo, la carpeta es `~/.claude/skills/mkt-mensajes/`. Si `python` no existe, probá `python3` o `py`. Sus paneles salen en inglés: a la persona le contás el resultado en castellano, corto y sin nombres de comandos.

```bash
market.py sold --item "Mouse" --price 45.000 --buyer "Ana"      # --paid lo que le costó · --where si no fue Marketplace · --date
market.py sales                                                   # todo
market.py sales --month 2026-12
```

1. Anotá solo lo que la persona dice que vendió, con el precio que cobró. Si falta el precio, preguntalo.
2. `sold` lo marca vendido, cierra el trato y avisa dónde más estaba publicado. Recordale que lo marque como vendido en Facebook: no lo hagas vos.
3. Mostrá el total, cuántas ventas, qué porcentaje del precio publicado cobró, los días que tardó y la ganancia si se sabe el costo. Cerrá con UNA conclusión que salga de esos números.
4. Queda en `~/.claude/marketplace/sales.csv`, que se abre con Excel. Para corregir una venta mal cargada, mostrale el renglón, cambialo con su sí y volvé a mostrar el total.
