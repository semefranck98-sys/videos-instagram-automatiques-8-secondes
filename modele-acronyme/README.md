# Modèle « acronyme retourné » (7,2 s)

Une accroche qui choque, puis chaque lettre du mot devient une qualité.
Structure reprise, texte d'origine : ne pas reprendre le mot, les images ni le son du Reel étudié dans le fichier vidéo.

| Temps | Texte | Image à filmer |
|---|---|---|
| 0 à 2,7 s | l'accroche, visible dès la première image | téléphone au sol, mouvement qui vient vers la caméra |
| 2,7 à 4,2 s | un mot par lettre, le son monte ici | retour du mouvement, on s'éloigne |
| 4,2 à 6,4 s | la liste complète reste à l'écran | 2e répétition, qui finit collée à la caméra |
| 6,4 à 7,2 s | l'accroche revient | coupe franche, regard caméra, puis la vidéo reboucle |

```bash
cd modele-acronyme/src
node rendre.js larve.json ../videos/larve-demo.mp4 demo
node rendre.js larve.json sortie.mp4 video.mp4 0:6.4,8:0.8   # plans debut:duree
```

Le texte et les temps se changent dans `larve.json`. La vidéo sort sans son : ajouter l'audio dans Instagram, avec la montée du son sur le premier mot (2,7 s).
