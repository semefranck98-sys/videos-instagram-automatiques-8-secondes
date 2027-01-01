# videos-instagram-automatiques-8-secondes

Reels Instagram animés de 8 secondes (1080 x 1920, 30 i/s), dessinés en code.

- `attraction/videos/` : les 7 Reels d'attraction prêts à publier
- `attraction/legendes.md` : les légendes et le jour prévu pour chaque Reel
- `attraction/voix-off.md` : le script à lire pour les Reels à voix off
- `attraction/src/` : les sources (personnages, scènes, musique, rendu)
- `archive/serie-1-texte/` : première série en texte animé, remplacée (sources seulement)

- `modele-acronyme/` : modèle de texte à poser sur une vidéo filmée
- `PILOTAGE.md` : les règles d'amélioration et le journal

La publication passe par Metricool, pas par ce dépôt.

## Refaire les vidéos

Il faut Node avec Playwright et Chromium, Python 3 avec numpy, et ffmpeg.

```bash
mkdir -p tmp attraction/videos
node attraction/src/render.js "$PWD/tmp" prev   # images d'aperçu, et repères pour le son
python3 attraction/src/audio.py "$PWD/tmp"      # musique
node attraction/src/render.js "$PWD/tmp"        # vidéos finales
```

Les textes, scènes et couleurs se modifient dans `attraction/src/page.html`.

Polices : Anton et Montserrat, licences dans `attraction/src/`.
