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

## Variante « années » (`resolution.json`)

Même rythme : la question d'abord, puis les années qui tombent de 2,7 à 4,2 s, la dernière défilant à rebours. Le texte reste en haut, au-dessus de la personne filmée.
Plans utilisés pour les pompes du 30/12 : `16.99:6.4,16.19:0.8` (point bas du mouvement à 2,7 s et 6,3 s, boucle sans raccord visible). Les vidéos filmées ne sont pas mises dans ce dépôt public.

Version avec la montée sur les haltères : `5.4:1:1.25,6.4:2.4:4,8.8:5.8` (troisième nombre : la vitesse ; l'attente avant la première pompe est accélérée 4 fois).
