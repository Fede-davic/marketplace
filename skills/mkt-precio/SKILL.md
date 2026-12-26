---
name: mkt-precio
description: "Busca a cuánto se vendió de verdad el mismo producto en la zona, no a cuánto lo publican, y da el precio para publicar y el mínimo. Usar con «¿cuánto pido?», «¿a cuánto lo pongo?», «¿está caro?», «¿cuánto vale?»."
---

# Precio

Publicar, cualquiera publica cualquier número. Lo que vale es a cuánto se vendió.

1. **Modelo exacto:** marca, modelo, versión, estado, qué incluye. Si no se sabe, preguntá: la versión cambia el precio.
2. **Vendidos en Marketplace**, con el Chrome de la persona:
   `https://www.facebook.com/marketplace/search/?query=PALABRAS&availability=out%20of%20stock`
   Tiene que decir «Disponibilidad: Vendidos». Sin sesión abierta, poné la ciudad: `/marketplace/buenosaires/search?query=...`. No cuentes los que dicen «Pendiente». El número es el último precio publicado antes de venderse: aclaralo.
3. **Publicados hoy cerca:** la misma búsqueda sin `availability`, y Mercado Libre para saber cuánto sale nuevo. Son precios pedidos, no ventas.
4. **Quedate con los iguales:** mismo modelo, estado parecido, una sola unidad, que ande. Descartá combos, repuestos y precios de mentira ($1, $123). Decí cuántos sacaste.
5. **La cuenta:** escribí un archivo con una venta por línea, el precio primero, y corré:

```
$25.000 | 2026-12-10 | Marketplace | G305 blanco
$33.000 | 2026-12-12 | Marketplace | G305 con caja
```
```bash
python -I "${CLAUDE_SKILL_DIR}/comps.py" ventas.txt --item "Mouse Logitech G305" --sources "Marketplace" --asking 33.000 40.000
```

Si `python` no existe, probá `python3` o `py`. Si no hay ninguno, usá la venta del medio y decí que la sacaste a mano.

6. **Mostrá:** publicalo a · mínimo (secreto) · qué tan seguro es (con menos de 4 ventas, poco) · las 3 a 5 ventas más parecidas, con su link. Un usado nunca se publica más caro que el mismo nuevo.
7. Con su sí, guardalo:
   `python -I "${CLAUDE_SKILL_DIR}/../mkt-mensajes/market.py" item "Mouse Logitech G305" --list 35.000 --lowest 29.000`

Sin Chrome, pedí una captura de Marketplace con el filtro Disponibilidad → Vendidos. Sin ventas encontradas no hay precio: decilo y ofrecé una estimación rotulada como estimación.
