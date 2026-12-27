# Fiche de visite de la pompe à chaleur

But : ouvrir le coffret une seule fois, noter tout ce qu'il faut pour dessiner la carte, puis tout remettre comme avant.

Compter environ 2 heures, un jour doux.

**Danger : il y a du 400 V dans le coffret.** On ne met les mains dedans que disjoncteur coupé. Les mesures sous tension se font dehors, coffret fermé, au bout de fils qu'on a fait sortir.

« Thermostat » = le boîtier CIAT sans fil du salon.

## À préparer

- [ ] Adaptateur USB-RS485 isolé, avec sa résistance de 120 Ω **désactivée**
- [ ] Ordinateur portable sur batterie, chargeur débranché
- [ ] Script essayé une fois à la maison : `uv run ciat-heatpump/tools/listen.py --help`
- [ ] Multimètre, pied à coulisse ou règle, petit tournevis plat, téléphone
- [ ] 8 fils isolés d'environ 1 m (0,5 mm²), étiquetés J7-1, J7-2, J7-3, J8-1, J8-2, J8-3, J11-2, J11-3
- [ ] 3 fils Dupont femelles pour J9, rallongés à environ 1 m, étiquetés J9-1, J9-2, J9-3
- [ ] Connecteurs à levier (type Wago) : un par fil, plus un double
- [ ] Ruban isolant et colliers de serrage

## 1. Sur le thermostat, avant d'ouvrir

Prendre en photo, sans rien changer :

- [ ] Les paramètres `P07`, `P11`, `P13`, `P15`, `P99`, `P170`, `P450`, `P460`
- [ ] Le mode en cours (éco, confort ou programme) et les températures réglées
- [ ] La mémoire des alarmes

## 2. Couper le courant

1. Arrêter la pompe à chaleur sur le thermostat.
2. Attendre l'arrêt du compresseur, puis couper le disjoncteur. Ne pas le couper et le remettre plusieurs fois de suite : cela peut lancer l'appairage radio.
3. Ouvrir le coffret et attendre 5 minutes.
4. Vérifier au multimètre qu'il n'y a plus de tension sur l'arrivée électrique.

## 3. Prendre les photos

Avant de toucher à quoi que ce soit :

- [ ] Le coffret entier, de face
- [ ] Les borniers J7 à J13 de face, avec une règle sur la photo
- [ ] J7, J8 et J11 de côté, pour voir l'entrée des fils
- [ ] J9 et J10 vus de dessus, avec une règle
- [ ] Les puces à côté de J9 et de `W2`, assez près pour lire les inscriptions
- [ ] Le cavalier `W2` : quelles broches relie-t-il ?
- [ ] J11 : y a-t-il un cavalier entre 1 et 2 ? entre 2 et 3 ?
- [ ] J33, J45 et J46 : y a-t-il des fils ?
- [ ] Le bornier numéroté et le rail libre à côté
- [ ] Les parois et les passages de câbles, pour sortir l'antenne

## 4. Mesurer

| Mesure | mm |
|---|---|
| J11 : de la première à la dernière vis | |
| De la dernière vis de J11 à la première vis de J8 | |
| Trou d'entrée des fils : largeur × hauteur | |
| Hauteur de ce trou au-dessus de la tôle | |
| Du bord de la carte au premier serre-câble | |
| Place libre à côté de J11 et J8 : largeur × hauteur | |
| De la tôle au capot fermé | |
| J9 : de la première à la dernière broche | |
| Longueur de rail libre | |

Multimètre en mode « bip » (continuité), noter ce qui bipe :

| Test | Résultat |
|---|---|
| Chaque borne de J8 avec chaque broche de J9 | |
| Chaque borne de J8 avec chaque borne de J7 | |
| J8-3, puis chaque broche de J9, avec la terre | |

## 5. Brancher les fils

1. Brancher les fils sur J7, J8, J9, J11-2 et J11-3. Laisser le cavalier de J11 entre 1 et 2.
2. Sur J9, vérifier qu'aucun métal ne dépasse.
3. Faire sortir les fils loin des câbles de puissance et les attacher.
4. Mettre chaque bout de fil dans son propre connecteur. S'il y avait un cavalier entre J11-2 et J11-3, relier ces deux fils avec le connecteur double.
5. Refermer le coffret.

## 6. Remettre le courant et mesurer les tensions

Redémarrer la pompe à chaleur. Le thermostat peut afficher « Défaut sonde extérieure » pendant 30 minutes : c'est normal.

Mesurer au bout des fils, en continu (DC) puis en alternatif (AC) :

| Bornier | 1-terre | 2-terre | 3-terre | 1-2 | 1-3 | 2-3 |
|---|---|---|---|---|---|---|
| J7 | | | | | | |
| J8 | | | | | | |
| J9 | | | | | | |

- **Plus de 25 V avec la terre** (sauf du 24 V continu bien stable) : couper le disjoncteur et arrêter là.
- **Plus de 5 V continu entre deux fils** : l'un des deux est une alimentation. Ne pas brancher ces deux fils sur l'adaptateur.
- **Moins de 5 V entre deux fils** : on peut les brancher sur l'adaptateur.

## 7. Écouter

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

## 8. Essai du mode hors-gel (facultatif)

À faire seulement si on l'a décidé avant : on change un réglage de la pompe à chaleur, puis on le remet.

1. Relier J11-2 et J11-3.
2. Mettre `P15` sur `ABSENCE`, puis `P99` sur `OUI`.
3. Le thermostat permet-il toujours de choisir éco et confort ? Photo.
4. Séparer les deux fils. Qu'affiche le thermostat ? Photo.
5. Relier à nouveau les deux fils. Le mode d'avant revient-il tout seul ?
6. Remettre `P15` à sa valeur de départ, puis `P99` sur `OUI`.

Si c'est l'inverse (fils reliés = hors-gel), le noter : la carte saura gérer les deux cas.

## 9. Tout remettre en place

1. Arrêter la pompe à chaleur, couper le disjoncteur, ouvrir, vérifier l'absence de tension.
2. Retirer tous les fils ajoutés.
3. Comparer les cavaliers de J11 et `W2` avec les photos.
4. Refermer, remettre le courant, redémarrer.
5. Vérifier :
   - [ ] `P15` a sa valeur de départ et `P99` est sur `OUI`
   - [ ] Le mode et les températures sont les mêmes qu'avant
   - [ ] Le compresseur démarre et il n'y a pas d'alarme
   - [ ] La température extérieure est revenue après 30 minutes
