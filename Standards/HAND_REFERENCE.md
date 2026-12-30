# Riferimento permanente — presa classica mano v002

## Fonti
- LDraw Parts Library, 3820/BrickLink 983, Orion Pobursky, correzione di Gerald Lasser, licenza CC BY 4.0: https://library.ldraw.org/parts/7189
- Coordinate dell'edizione aggiornata del componente: https://sources.debian.org/src/ldraw-parts-free/2502%2Bdfsg-2/parts/3820.dat
- BrickLink 983: https://www.bricklink.com/v2/catalog/catalogitem.page?P=983
- Specifica unità LDraw: https://www.ldraw.org/article/218.html

Nel riferimento LDraw aggiornato, la distanza tra le due estremità assiali della presa dopo l'allineamento descritto nell'header è 11 LDU, circa 4.4 mm (1 LDU ≈ 0.4 mm). Non è una quota CAD ufficiale del produttore. Il progetto usa 4.0 mm per ottenere una presa più piena conservando il design già accettato. Nessuna geometria esterna importata.

## Contratto v002 (solo mano)
- Profondità della presa lungo Y **locale del polso**: 4.0 mm (tolleranza 0.10 mm); prima 2.2 mm. Centro Y locale -0.20 mm, quindi estremi nominali -2.20 e +1.80 mm. Non misurare lungo Y mondo: il polso è inclinato.
- Diametro esterno 4.8 mm, interno 2.8 mm, apertura 100°, centro Z -1.8 mm: invariati. Stelo raggio 1.10 mm e top +1.62, clamp top +0.60, gap minimo 0.10 e target 0.20: invariati. Bevel preesistente 0.16 mm.
- Genera con hand_arc() in Tools/build_starter.py e quote del JSON, o append della collection ASSET__char_hand_c_grip_v002. Non riscalare intera mano o stelo. Non modificare la forma delle braccia v004, il polso, la posa, i materiali, il resto del personaggio.
- Per correzione su figura esistente, Tools/replace_hand_revision.py modifica esclusivamente la mesh clamp di mani compatibili, su una copia di lavoro. Controlla entrambe le mani, profondità e gap. Non ricreare altre parti.
