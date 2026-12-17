# Travailler sur le Mac et sur le PC de l'ESRF

Le dépôt GitHub est la seule version de référence. Le Mac et le PC de l'ESRF ont chacun leur copie (un clone), et on passe de l'un à l'autre avec `git pull` et `git push`. OneDrive ne sert plus à synchroniser le projet.

## Où est le projet

| Poste | Dossier |
|---|---|
| Mac | `~/Globale - Dossiers/01 — PRO — ESRF/Électronique — Conception/LN2-Thermo-Reader` |
| PC ESRF | `C:\Users\naitbena\GitHub\LN2-Thermo-Reader`, hors OneDrive (pas dans Documents, qui peut être redirigé vers OneDrive) |

Jamais de clone dans un dossier OneDrive : OneDrive et git écrivent tous les deux dans le dossier `.git`, et le dépôt finit corrompu.

## Installer le PC de l'ESRF (une seule fois)

Avec GitHub Desktop : *File → Clone repository*, choisir `ynsnait-lab/LN2-Thermo-Reader`, puis un dossier local hors OneDrive. Ensuite *File → Options → Git* : nom `ynsnait-lab`, e-mail `242017925+ynsnait-lab@users.noreply.github.com`.

Avec Git for Windows, dans un terminal :

```bat
mkdir %USERPROFILE%\GitHub
cd %USERPROFILE%\GitHub
git clone https://github.com/ynsnait-lab/LN2-Thermo-Reader.git
cd LN2-Thermo-Reader
git config user.name "ynsnait-lab"
git config user.email "242017925+ynsnait-lab@users.noreply.github.com"
```

Au premier `git push`, Git for Windows ouvre le navigateur pour se connecter à GitHub. La connexion est ensuite gardée.

Pas besoin de régler les fins de ligne : le fichier `.gitattributes` du dépôt s'en charge.

## La routine

En arrivant sur un poste :

```bash
git pull
```

Puis on travaille dans KiCad. Avant de partir, on ferme KiCad (il garde des fichiers verrous tant qu'il est ouvert), puis :

```bash
git status                       # ce qui a changé
git add -A
git commit -m "A1 : empreinte retournée, entraxe 25,4 mm"
git push
```

Règle à respecter : un seul poste à la fois sur le schéma et le PCB. Git ne sait pas fusionner deux modifications d'un même `.kicad_pcb` faites en parallèle ; si ça arrive, il faut choisir l'une des deux versions et refaire l'autre à la main. Donc toujours `git push` en partant et `git pull` en arrivant.

Si `git pull` refuse (« Your local changes would be overwritten »), il reste des modifications non enregistrées sur ce poste. Il ne faut pas forcer : soit on les commite et on pousse, soit on demande avant de les jeter.

## Messages de commit

Une ligne qui dit ce qui change sur la carte, avec les références :

- `R4 : 806 kΩ → 787 kΩ pour la marge de la protection 5 V`
- `Ajout de la mesure de tension batterie`
- `Docs : plan de mise en service mis à jour pour la V1.9.3`

## Publier une version

Quand une version est prête à fabriquer :

1. Mettre la révision dans les cartouches (schémas et PCB) et dans `CHANGELOG.md`.
2. Générer les fichiers de fabrication avec le plugin Fabrication Toolkit. Ils arrivent dans `hardware/LN2_Thermo/production/`, que git ignore.
3. Créer le tag et le pousser :

   ```bash
   git tag -a v1.9.3 -m "V1.9.3 : corrections de la revue de novembre"
   git push --tags
   ```

4. Sur GitHub, créer la Release du tag et y joindre le zip de fabrication.

Les fichiers de fabrication ne vont jamais dans la branche principale : ils se régénèrent à partir du projet, et une Release garantit que le zip envoyé au fabricant correspond au tag.

## Ce que git ignore

Les préférences locales de KiCad (`*.kicad_prl`), ses sauvegardes (`*-backups/`), caches et verrous, le dossier `production/` et les fichiers de CAO mécanique (`.step`, `.stl`, `.wrl`). Exception : les modèles 3D de la carte, dans `hardware/LN2_Thermo/LN2_libs/3d/`, sont versionnés pour que la vue 3D soit la même sur les deux postes. La liste complète est dans `.gitignore`.
