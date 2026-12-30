# Visite 2 : brancher et écouter

But : savoir si J8 ou J9 donne des données, puis tout remettre comme avant. À faire après la [visite 1](visit-1-checklist.md), une fois l'adaptateur reçu. La liste des bornes à brancher sera revue avec les photos de la visite 1.

Compter environ 1 h 30, en partie chauffage arrêté.

**Danger : il y a du 400 V dans le coffret.** On ne met les mains dedans que disjoncteur coupé. Les mesures sous tension se font dehors, coffret fermé, au bout de fils qu'on a fait sortir.

« Thermostat » = le boîtier CIAT sans fil du salon.

## À préparer

- [ ] Adaptateur USB-RS485 isolé, avec sa résistance de 120 Ω **désactivée**
- [ ] Ordinateur portable sur batterie, chargeur débranché
- [ ] Script essayé une fois à la maison : `uv run ciat-heatpump/tools/listen.py --help`
- [ ] Multimètre, petit tournevis plat, téléphone
- [ ] Les photos de la visite 1
- [ ] 8 fils isolés d'environ 1 m (0,5 mm²), étiquetés J7-1, J7-2, J7-3, J8-1, J8-2, J8-3, J11-2, J11-3
- [ ] 4 fils Dupont femelles pour J9, rallongés à environ 1 m, étiquetés J9-1 à J9-4
- [ ] Connecteurs à levier (type Wago) : un par fil, plus un double
- [ ] Ruban isolant et colliers de serrage

## 1. Sur le thermostat, avant d'ouvrir

Prendre en photo le mode en cours, les températures réglées, `P15` et `P99`.

## 2. Couper le courant

1. Arrêter la pompe à chaleur sur le thermostat.
2. Attendre l'arrêt du compresseur, puis couper le disjoncteur. Ne pas le couper et le remettre plusieurs fois de suite : cela peut lancer l'appairage radio.
3. Ouvrir le coffret et attendre 5 minutes.
4. Vérifier au multimètre qu'il n'y a plus de tension sur l'arrivée électrique.

## 3. Brancher les fils

1. Brancher les fils sur J7, J8, J9, J11-2 et J11-3. Laisser le cavalier de J11 entre 1 et 2.
2. Sur J9, vérifier qu'aucun métal ne dépasse.
3. Faire sortir les fils loin des câbles de puissance et les attacher.
4. Mettre chaque bout de fil dans son propre connecteur. S'il y avait un cavalier entre J11-2 et J11-3, relier ces deux fils avec le connecteur double.
5. Refermer le coffret.

## 4. Remettre le courant et mesurer les tensions

Redémarrer la pompe à chaleur. Le thermostat peut afficher « Défaut sonde extérieure » pendant 30 minutes : c'est normal.

Mesurer au bout des fils, en continu (DC) puis en alternatif (AC) :

| Bornier | 1-terre | 2-terre | 3-terre | 4-terre | 1-2 | 1-3 | 2-3 | 1-4 | 2-4 | 3-4 |
|---|---|---|---|---|---|---|---|---|---|---|
| J7 | | | | – | | | | – | – | – |
| J8 | | | | – | | | | – | – | – |
| J9 | | | | | | | | | | |

- **Plus de 25 V avec la terre** (sauf du 24 V continu bien stable) : couper le disjoncteur et arrêter là.
- **Plus de 5 V continu entre deux fils** : l'un des deux est une alimentation. Ne pas brancher ces deux fils sur l'adaptateur.
- **Moins de 5 V entre deux fils** : on peut les brancher sur l'adaptateur.

## 5. Écouter

Le script écoute seulement, il n'envoie rien. Ne brancher que deux fils à la fois.

1. Brancher J8-1 sur A et J8-2 sur B.
2. Lancer la recherche (environ 5 minutes) :

   ```bash
   uv run ciat-heatpump/tools/listen.py scan /dev/cu.usbserial-XXXX
   ```

3. Si rien n'apparaît, inverser A et B et recommencer.
4. Faire pareil avec les deux fils de données de J9.
5. Si un réglage donne des résultats, enregistrer 20 minutes avec ses valeurs :

   ```bash
   uv run ciat-heatpump/tools/listen.py record /dev/cu.usbserial-XXXX --baud 9600 --parity N --seconds 1200
   ```

6. Pendant l'enregistrement, passer d'éco à confort sur le thermostat, changer la température de 0,5 °C puis la remettre, ouvrir les paramètres. **Noter l'heure de chaque action**, et celle des démarrages du compresseur.

Si tout reste silencieux, c'est aussi une réponse utile.

## 6. Essai du mode hors-gel (facultatif)

Pas utile pour l'instant : ce mode vise 15 °C au maximum, trop froid pour la maison.

À faire seulement si on l'a décidé avant : on change un réglage de la pompe à chaleur, puis on le remet.

1. Relier J11-2 et J11-3.
2. Mettre `P15` sur `ABSENCE`, puis `P99` sur `OUI`.
3. Le thermostat permet-il toujours de choisir éco et confort ? Photo.
4. Séparer les deux fils. Qu'affiche le thermostat ? Photo.
5. Relier à nouveau les deux fils. Le mode d'avant revient-il tout seul ?
6. Remettre `P15` à sa valeur de départ (`NON UTILISEE`), puis `P99` sur `OUI`.

Si c'est l'inverse (fils reliés = hors-gel), le noter : la carte saura gérer les deux cas.

## 7. Tout remettre en place

1. Arrêter la pompe à chaleur, couper le disjoncteur, ouvrir, vérifier l'absence de tension.
2. Retirer tous les fils ajoutés.
3. Comparer les cavaliers de J11 et `W2` avec les photos de la visite 1.
4. Refermer, remettre le courant, redémarrer.
5. Vérifier :
   - [ ] `P15` a sa valeur de départ et `P99` est sur `OUI`
   - [ ] Le mode et les températures sont les mêmes qu'avant
   - [ ] Le compresseur démarre et il n'y a pas d'alarme
   - [ ] La température extérieure est revenue après 30 minutes
