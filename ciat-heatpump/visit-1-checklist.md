# Visite 1 : photos et mesures

But : répondre aux premières questions, sans adaptateur et sans rien brancher. Le disjoncteur reste coupé pendant toute l'ouverture.

Compter environ 45 minutes, chauffage arrêté pendant ce temps.

Une version à imprimer, avec les photos de la carte et la place pour écrire, existe en PDF. Elle n'est pas dans ce dépôt public.

**Danger : il y a du 400 V dans le coffret.** On ne l'ouvre que disjoncteur coupé.

## À préparer

- [ ] Téléphone chargé et lampe
- [ ] Multimètre
- [ ] Pied à coulisse et réglet
- [ ] Une grande règle ou un tasseau droit
- [ ] Tournevis pour le capot
- [ ] Cette fiche et un stylo

## 1. Sur le thermostat (fait le 30/12/2026, valeurs dans le [README](README.md))

1. Depuis l'accueil, un appui ouvre le menu général, sur « Retour ».
2. Tourner de 2 crans à gauche : « Paramétrage groupe » (icône outils). Vérifier le nom, puis appuyer.
3. « Niveau d'accès », puis « Accès niveau 3 » (ou 2, selon le code) : régler chaque chiffre du code en tournant, appuyer pour passer au suivant. S'il propose « Saisir nouveau code », répondre NON.
4. Ouvrir les sous-menus ci-dessous et faire défiler en tournant, sans appuyer sur un paramètre.

Prendre en photo, sans rien changer :

- [ ] « Paramètres machine » : `P07`, `P11`, `P13`, `P15`, `P99`
- [ ] « Paramètres réglage » : `P170`
- [ ] « Paramètres lecture » : `P450`, `P460`
- [ ] « Mémoire alarmes »
- [ ] Menu général, 4 crans à gauche, « Mode fonctionnement », « Mode chaud » : la marche en cours (éco, confort ou programme) et les températures

Ne jamais valider « Marche/Arrêt », « Mise en service » ni « Reset alarmes ». Ne pas modifier `P99` : sur NON, la pompe à chaleur ne peut plus démarrer. Ne pas garder le bouton appuyé : cela peut remettre un compteur à zéro.

## 2. Couper le courant

1. Arrêter la pompe à chaleur sur le thermostat et attendre l'arrêt du compresseur.
2. Couper le disjoncteur, une seule fois. Le couper et le remettre plusieurs fois de suite peut lancer l'appairage radio.
3. Ouvrir le coffret et attendre 5 minutes.
4. Essayer le multimètre (V~) sur une prise, puis vérifier qu'il n'y a plus de tension à l'arrivée électrique (bas du filtre) et sur le bornier bleu et vert de la carte. S'il reste plus de 10 V, refermer et arrêter là.
5. Réessayer le multimètre sur la prise.

## 3. Photos

- [ ] **A, B (macro)** : les deux petites puces noires à 8 pattes, A à gauche de J10, B à gauche du cavalier `W2`. On doit pouvoir lire les inscriptions : éclairer de côté, essayer plusieurs angles
- [ ] **C (macro)** : J10, J9 et `W2` vus de dessus, avec un réglet. Quelles broches le cavalier de `W2` relie-t-il ?
- [ ] **D** : J11, J8 et J7 vus de dessus, avec un réglet
- [ ] **E** : les mêmes de côté, pour voir l'entrée des fils. Y a-t-il un cavalier sur J11 entre 1 et 2 ? entre 2 et 3 ?
- [ ] **F** : la tôle libre à droite de la carte, avec un réglet
- [ ] **G** : le bornier numéroté (bornes 1 à 13) et le rail libre à côté
- [ ] **H** : les trous de sortie des câbles, pour l'antenne
- [ ] **I** : le coffret entier, de face

## 4. Mesures

| N° | Mesure | Attendu | mm |
|---|---|---|---|
| 1 | J11 : de la vis 3 à la vis 1 | 10 | |
| 2 | De la vis 1 de J11 à la vis 3 de J8 | 7 | |
| 3 | Du bord de la carte au premier serre-câble | 25 | |
| 4 | Tôle libre à droite de la carte : largeur × hauteur | 130 × 115 | |
| 5 | Longueur de rail libre | 100 | |
| 6 | Trou d'entrée des fils : largeur × hauteur | | |
| 7 | Du bas de ce trou jusqu'à la tôle | | |
| 8 | De la tôle au capot fermé | | |
| 9 | J9 : de la broche 1 à la broche 4 | 7,5 | |

## 5. Tests de continuité (le « bip »)

Toujours disjoncteur coupé. Mettre B si ça sonne, – sinon.

| | J9-1 | J9-2 | J9-3 | J9-4 | J7-1 | J7-2 | J7-3 | terre |
|---|---|---|---|---|---|---|---|---|
| J8-1 | | | | | | | | |
| J8-2 | | | | | | | | |
| J8-3 | | | | | | | | |

Puis chaque broche de J9 (1 à 4) avec la terre, prise sur le bornier jaune et vert de la carte.

## 6. Refermer

1. Vérifier que rien n'a été oublié dans le coffret et que les cavaliers n'ont pas bougé.
2. Refermer, remettre le courant, redémarrer la pompe à chaleur.
3. Vérifier :
   - [ ] Le mode et les températures sont les mêmes qu'avant
   - [ ] Le compresseur démarre et il n'y a pas d'alarme
   - [ ] La température extérieure est revenue. « Défaut sonde extérieure » peut s'afficher pendant 30 minutes, c'est normal
