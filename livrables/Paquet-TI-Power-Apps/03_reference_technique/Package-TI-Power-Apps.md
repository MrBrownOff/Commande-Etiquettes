# Package TI : mise à jour de Power Apps suite aux changements du format d'impression

Dépôt source : MrBrownOff/Commande-Etiquettes (branche principale, état au 2026-11-30, dernier commit 20fdfcc).
Portée : ce que Power Apps lit dans le dépôt (JPG et PDF d'étiquettes) et ce qui a changé depuis le 2026-11-24.

Limite : le dépôt ne contient ni export Power Apps ni formules Power Fx. Ce document décrit donc les changements côté fichiers et règles, et une liste de vérifications à faire dans l'application. Il ne prétend pas indiquer quelle formule précise modifier.

## 1. Résumé des changements

| # | Changement | Date | Commit | Impact probable sur Power Apps |
|---|---|---|---|---|
| 1 | Fichiers rangés par format dans des sous-dossiers `3_25` et `2_25` (copies à plat supprimées) | 2026-11-24 | 9b1772d | Chemins d'accès aux JPG et PDF à revoir |
| 2 | Suffixe `_2-25` / `_3-25` sur certains fichiers, retiré à l'affichage | 2026-11 | a9cb352, 726ddca, 7e3fa7d | Correspondance référence / nom de fichier |
| 3 | PDF imprimeur : TrimBox et BleedBox conservées sur chaque page générée | 2026-11-26 | c6dec5a | Seulement si Power Apps produit ou transforme le PDF d'impression |
| 4 | 4 PDF maîtres remplacés (CMYK direct, sans profil ICC) | 2026-11-26 | c6dec5a, ccffa84 | Fichiers à re-synchroniser, mise en cache à vider |
| 5 | Nouvelle étiquette `Autres_longueurs-3_25` (PDF et JPG) | 2026-11-30 | ebde980, 20fdfcc | Nouvelle entrée à ajouter dans la liste des étiquettes |
| 6 | Libellé du format affiché sur les vues Marketing et Représentants | 2026-11 | 7a6cd92, a9cb352 | Affichage seulement |

## 2. Structure des dossiers (changement 1)

Nouvelle structure, à utiliser comme seule source :

```
public/labels/3_25/<référence>.jpg       (393 fichiers)
public/labels/2_25/<référence>.jpg       (57 fichiers)
public/labels-pdf/3_25/<référence>.pdf   (365 fichiers)
public/labels-pdf/2_25/<référence>.pdf   (57 fichiers)
```

Les dossiers `public/pro-pack`, `pro-pack-pdf`, `fanions`, `fanions-pdf` restent à plat, inchangés.

Ordre de recherche appliqué par l'application web (src/utils/assetPaths.ts), à reproduire dans Power Apps si la référence n'indique pas le format :

1. `labels/3_25/<réf>.jpg` ou `labels-pdf/3_25/<réf>.pdf`
2. `labels/2_25/<réf>.jpg` ou `labels-pdf/2_25/<réf>.pdf`
3. Ancien emplacement à plat `labels/<réf>.jpg` ou `labels-pdf/<réf>.pdf` (repli seulement)
4. Pour les JPG uniquement : racine `public/<réf>.jpg`

Un candidat qui renvoie une page HTML (404 déguisé du serveur) doit être traité comme absent, puis le candidat suivant est essayé.

À vérifier dans Power Apps : toute URL ou chemin construit avec `labels/` ou `labels-pdf/` sans sous-dossier de format ne trouvera plus les fichiers retirés de la racine.

## 3. Convention de nommage (changement 2)

- Tous les fichiers de `2_25` se terminent par `_2-25` (57 sur 57, vérifié).
- Dans `3_25`, 12 PDF se terminent par `_3-25`; les autres n'ont pas de suffixe (certains ont les deux variantes, ex. `BC0961321_3-25` et `BC0961321_2-25` dans l'autre dossier).
- Le suffixe fait partie du nom de fichier, donc de la clé de recherche. À l'affichage il est retiré et remplacé par le libellé du format (2 x 2,25 po ou 2 x 3,25 po).
- Le même nom de base peut exister dans les deux formats : la clé unique est dossier de format + nom de fichier, pas la référence seule.

Écarts relevés en 3_25 (PDF sans JPG correspondant) : `BC0961322`, `BC0961325`, `BE0961321`, `BE0961322`, `CN0388518`, `CW3002939`, `CW3002949`, `MM1681307`, `MM1682336`, `MN0968435`. L'application web gère le cas par repli; Power Apps doit prévoir un repli équivalent ou un visuel de remplacement.
Inversement, 38 JPG de 3_25 n'ont pas de PDF : l'impression utilisera alors le JPG sans traits de coupe.

## 4. Format d'impression du PDF imprimeur (changement 3)

Règles appliquées par `src/utils/printerExport.ts` :

- Un PDF maître est une page avec fond perdu et traits de coupe. Sa TrimBox donne la taille réelle de l'étiquette.
- Le ratio d'échelle est calculé sur la TrimBox, jamais sur la page entière : `ratio = min(largeur cible / largeur TrimBox, hauteur cible / hauteur TrimBox)`.
- Formats cibles : 2 x 3,25 po par défaut; 2 x 2,25 po pour les maîtres de ce format. Si le PDF a une TrimBox, c'est elle qui décide du format, peu importe la catégorie affichée.
- Chaque page générée a exactement la taille du maître mis à l'échelle (largeur page = largeur maître x ratio), sans marge blanche ajoutée. Une page par exemplaire commandé.
- NOUVEAU : la TrimBox et la BleedBox du maître sont recopiées sur chaque page générée, décalées de l'origine de la MediaBox puis multipliées par le ratio. Avant ce correctif, les pages générées n'avaient aucune de ces boîtes et l'imprimeur ne pouvait pas lire la zone de coupe.
- Repli JPG : page à la taille de l'image, sans TrimBox ni traits de coupe. L'app signale ces références (`noCropMarksItems`).

Si Power Apps ne fait que consulter ou envoyer le bon de commande à l'application web, rien à changer ici. Si Power Apps (ou un flux Power Automate) assemble lui-même le PDF d'impression, il doit reproduire exactement ces règles, en particulier la recopie de TrimBox et BleedBox. Un PDF simplement fusionné sans conserver ces boîtes serait refusé par le RIP de l'imprimeur.

## 5. PDF maîtres remplacés (changement 4)

Mesures faites sur les fichiers du dépôt (unités : points PDF, 72 pt = 1 po). Format des boîtes : [x min, y min, x max, y max].

| Fichier | Dossier | MediaBox | TrimBox | BleedBox | Profil ICC |
|---|---|---|---|---|---|
| BC0961324-NEW_2-25.pdf | 2_25 | 0 0 216 234 | 36 36 180 198 | 18 18 198 216 | Retiré, DeviceCMYK |
| BE0961324-NEW_2-25.pdf | 2_25 | 0 0 216 234 | 36 36 180 198 | 18 18 198 216 | Retiré, DeviceCMYK |
| CM0844280_3-25.pdf | 3_25 | 0 0 225 315 | 40,5 40,5 184,5 274,5 | 31,5 31,5 193,5 283,5 | Retiré, DeviceCMYK |
| MT1108062-PQT.pdf | 3_25 | 0 0 225 315 | 40,5 40,5 184,5 274,5 | 31,5 31,5 193,5 283,5 | Retiré, DeviceCMYK |

Taille de coupe réelle : 144 x 162 pt (2 x 2,25 po) pour les deux maîtres 2_25; 144 x 234 pt (2 x 3,25 po) pour les deux maîtres 3_25.
Aussi : le texte fantôme « EU120 / 1528 » a été retiré de BC/BE0961324-NEW_2-25. Les couleurs sont en CMYK direct (config « PDF Optimal »), le Pantone 021 C reste en couleur d'accompagnement pour CM0844280_3-25 et MT1108062-PQT.

Action TI : si Power Apps ou SharePoint garde une copie de ces 4 PDF, la remplacer et vider tout cache (les fichiers ont changé à nom identique).

## 6. Nouvelle étiquette (changement 5)

| Élément | Valeur |
|---|---|
| Référence / nom de fichier | `Autres_longueurs-3_25` |
| PDF | `public/labels-pdf/3_25/Autres_longueurs-3_25.pdf` |
| JPG | `public/labels/3_25/Autres_longueurs-3_25.jpg` |
| MediaBox | 0 0 216 306 (3 x 4,25 po) |
| TrimBox | 36 36 180 270, soit 144 x 234 pt (2 x 3,25 po) |
| BleedBox | 18 18 198 288 (fond perdu de 18 pt = 0,25 po) |
| ICC | Aucun, DeviceCMYK |

Action TI : ajouter cette référence à la liste d'étiquettes de Power Apps (source de données, catégorie, libellé « Autres longueurs »). Note : son fond perdu est de 0,25 po, alors que CM0844280_3-25 et MT1108062-PQT ont 0,125 po. Le calcul sur la TrimBox gère les deux, aucun codage en dur du fond perdu ne doit exister côté Power Apps.

## 7. Liste de contrôle pour la TI

1. Rechercher dans Power Apps toute URL, formule ou collection contenant `labels/`, `labels-pdf/`, `.jpg` ou `.pdf` et vérifier que le chemin passe par `3_25` puis `2_25`.
2. Vérifier la gestion du suffixe `_2-25` / `_3-25` (affichage sans suffixe, recherche avec suffixe).
3. Si une source de données (SharePoint, Dataverse, Excel) liste les étiquettes : ajouter `Autres_longueurs-3_25`, confirmer qu'aucune référence n'est en double entre formats.
4. Vérifier la présence d'un repli quand un PDF ou un JPG est absent (liste de la section 3).
5. Si Power Apps ou Power Automate génère le PDF d'impression : appliquer les règles de la section 4, puis ouvrir un PDF de test dans Acrobat (Préflight ou Boîtes de page) et confirmer que TrimBox et BleedBox existent et mesurent 144 x 234 pt (ou 144 x 162 pt).
6. Remplacer les 4 PDF de la section 5 et vider les caches.
7. Test final : commander une étiquette 2 x 2,25, une 3 x 3,25 (MT1108062-PQT) et `Autres_longueurs-3_25`, comparer avec la sortie de l'application web.

## 8. Informations manquantes à confirmer par le demandeur

- Fonction exacte de Power Apps : simple consultation des étiquettes, saisie de commande, ou génération du PDF imprimeur ?
- Source de données de la liste d'étiquettes (SharePoint, Dataverse, Excel) et mode d'accès aux fichiers du dépôt (URL GitHub Pages, serveur nginx, autre).
- Un export de l'application (.msapp ou solution) permettrait d'indiquer les formules exactes à modifier.

## 9. Format affiché sur les fiches (ajout du 2026-12-03)

Le format de l'étiquette affiché sur les fiches de l'application web est déterminé par le dossier du fichier : `3_25` donne 2 x 3,25 po, `2_25` donne 2 x 2,25 po. Priorité : dossier, puis catégorie détectée dans le PDF, puis suffixe du nom. Le script `scripts/check_label_formats.py` vérifie que chaque dossier correspond à la TrimBox des PDF (422 PDF examinés, 0 erreur) et que le suffixe et le dossier concordent. Il est exécuté avant le build du déploiement. Dans le paquet, il est dans `04_outils/` et accepte en argument le dossier qui contient `labels` et `labels-pdf`.
