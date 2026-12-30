---
name: lego-materials-faces
description: Materiali plastica ABS, colori coerenti, facce stampate, torso decorato, espressioni intercambiabili e UV per personaggi.
---

# Materiali e stampe
- Riusa palette JSON/materiali esistenti. Principled BSDF metallic 0, roughness 0.20–0.32, specular IOR ragionevole; converti sRGB in linear per impostare shader direttamente via bpy. Nessuna emissione per plastica.
- Il volto è stampato sulla superficie cilindrica: UV map o decal aderente alla superficie, offset minimo (0.01–0.025 mm se decal). Occhi/bocca piatti, senza sfere o tubi 3D. Riferimento frontale -Y. Face id e texture separata per ogni espressione.
- Modifica un materiale su copia/override con nome versione, non ri-colorare gli altri personaggi per errore. Evita materiale per ogni faccia; texture UV e materiale condivisibile.
- Verifica vista frontale, 3/4 e laterale: niente decal sospese, z-fight o schiacciamenti. Verifica sotto luce neutra (non interpretare il contrasto di una sola luce come differenza colore).
- Se richiesto lip-sync, prepara set di texture per forme bocca e switch discreto; non deformare la testa.
