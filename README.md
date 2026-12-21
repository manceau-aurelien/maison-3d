# Ma maison en 3D

[Ouvrir la visite 3D](https://manceau-aurelien.github.io/maison-3d/) sur téléphone ou ordinateur. Pour explorer les deux niveaux hors ligne, télécharge [index.html](./index.html) avec le bouton **Download raw file** de GitHub, puis ouvre le fichier dans un navigateur.

![Rendu 3D du rez-de-chaussée et de l’étage](./Apercu.jpg)

## Explorer la maison

- **3D** — Maintiens le clic gauche pour déplacer la caméra autour de la maison dans le sens de la souris. Utilise la molette pour zoomer et le clic droit pour déplacer la vue.
- **Plan** — Clique sur le repère d’une pièce pour y entrer. Le curseur de coupe permet de voir au-dessus des murs. Tu peux masquer les meubles.
- **Visite sur téléphone** — Pousse le joystick en bas à gauche vers le haut pour avancer, vers le bas pour reculer ou sur les côtés pour te décaler. Plus tu l’éloignes du centre, plus tu marches vite. Relâche-le pour t’arrêter. Tu peux faire glisser un autre doigt sur la pièce pour regarder autour de toi tout en marchant. Utilise le menu **Pièces** pour changer de niveau.
- **Visite sur ordinateur** — Maintiens le clic gauche pour regarder autour de toi. Déplace-toi avec les flèches ou ZQSD. Les chevrons changent de pièce, et Échap ramène à la maquette.
- **Ensemble** — Affiche les deux niveaux côte à côte ou superposés.

Les dimensions sont estimées. Le mobilier est simplifié et certaines parties de la maison ne sont pas représentées.

## Utiliser le modèle

[Maison.blend](./Maison.blend) contient la scène Blender avec les textures intégrées et les objets classés par niveau. [Maison.glb](./Maison.glb) permet d’importer la maquette dans un autre logiciel 3D. Les deux aperçus JPEG sont des rendus de la maquette. Toutes les textures sont générées par le script [surfaces.py](./src/surfaces.py).

## Reconstruire la visionneuse

Depuis la racine du dépôt, avec Node.js et npm installés, exécute les commandes suivantes.

```sh
npm ci
npm run build
```

Le script assemble le modèle GLB, les données de coupe, l’aperçu et le code Three.js dans un seul fichier `index.html`.

## Régénérer la géométrie et les rendus

Cette étape facultative remplace les fichiers du modèle. Les scripts utilisent Blender 5.3, Python, NumPy et Pillow. La planche d’aperçu utilise les polices Georgia et Segoe UI de Windows.

```sh
python src/surfaces.py
blender -b --factory-startup --python src/maison.py -- caps
blender -b --factory-startup --python src/maison.py -- export haut
blender -b --factory-startup --python src/maison.py -- rez
python src/planche.py
npm run build
```
