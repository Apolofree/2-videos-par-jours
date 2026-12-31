# Publication — semaine 1

Démarrage : **lundi 4 janvier 2027**.
Horaires : **07:00 et 18:00 UTC**, à adapter à votre fuseau horaire.
Rythme : **2 vidéos par jour pendant 7 jours**, soit 14 vidéos.

## Calendrier

| Date | Heure UTC | Script | Titre |
| --- | --- | --- | --- |
| 2027-01-04 | 07:00 | `01-octopus.json` | L’octopus a trois cœurs |
| 2027-01-04 | 18:00 | `02-poisson-archer.json` | Le poisson archer projette de l’eau |
| 2027-01-05 | 07:00 | `03-cameleon.json` | Le caméléon change de couleur pour communiquer |
| 2027-01-05 | 18:00 | `04-pie-miroir.json` | La pie et le test du miroir |
| 2027-01-06 | 07:00 | `05-corbeau-outils.json` | Le corbeau qui fabrique des outils |
| 2027-01-06 | 18:00 | `06-axolotl.json` | L’axolotl régénère ses membres |
| 2027-01-07 | 07:00 | `07-grenouille-bois.json` | La grenouille des bois survit au gel |
| 2027-01-07 | 18:00 | `08-platypus.json` | Le platypus pond des œufs |
| 2027-01-08 | 07:00 | `09-crevette-pistolier.json` | La crevette-pistolier crée une onde de choc |
| 2027-01-08 | 18:00 | `10-papillon-pattes.json` | Le papillon goûte avec ses pattes |
| 2027-01-09 | 07:00 | `11-loutre-mer.json` | La loutre de mer se tient la patte en dormant |
| 2027-01-09 | 18:00 | `12-rat-taupe-nu.json` | Le rat-taupe nu supporte peu d’oxygène |
| 2027-01-10 | 07:00 | `13-requin-baleine.json` | Le requin-baleine se nourrit en filtrant l’eau |
| 2027-01-10 | 18:00 | `14-tardigrade.json` | Le tardigrade résiste à des conditions extrêmes |

## Générer les vidéos

```bash
cd animal-videos
python3 generate_all.py --output-dir output --font /chemin/vers/Police.ttf
```

Vérifier chaque MP4 avant de le programmer.

## TikTok

1. Importer la vidéo dans TikTok.
2. Ajouter le titre, la description et les hashtags.
3. Choisir **Programmer** et sélectionner la date et l’heure du calendrier.

## YouTube Shorts

1. Ouvrir YouTube Studio.
2. Créer → Téléverser la vidéo.
3. Choisir **Planifier** et sélectionner la date et l’heure du calendrier.

## Validation groupée

- Vérifier les faits et les sources des 14 scripts.
- Vérifier les licences des médias utilisés.
- Regarder les 14 MP4 en entier.
- Programmer les vidéos une par une selon le calendrier, sans publication automatique via cron.
