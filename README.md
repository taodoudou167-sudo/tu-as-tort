# Tu as tort

Un chat qui te répond toujours « Tu as tort. », avec une raison précise.

L'IA (Qwen 2.5, 1,5 milliard de paramètres) tourne **directement dans le navigateur**, grâce à WebGPU.
Tout est servi par ce site GitHub Pages : aucune autre IA, aucun autre site.

- Site : https://taodoudou167-sudo.github.io/tu-as-tort/
- Premier passage : environ 880 Mo à télécharger, une seule fois, ensuite gardés sur l'appareil.
- Il faut un navigateur avec WebGPU : Safari 26 (iPadOS 26) ou plus récent, Chrome ou Edge récents.
- Sans WebGPU, un mode hors ligne sans IA trouve quand même une raison dans tes mots.
- Ajoute `?diag` à l'adresse pour voir ce que ton appareil sait faire.

## Comment c'est publié

`build.py` (lancé par `.github/workflows/publier.yml` à chaque modification) récupère le modèle
sur Hugging Face, l'ajoute au site et publie le tout sur GitHub Pages. Le modèle n'est jamais
stocké dans le dépôt.

Pour changer la façon dont l'IA répond, modifie `SYS` (les consignes) et `SHOTS` (les exemples)
en haut du script de `index.html`.

## Licences

- WebLLM 0.2.79 (`web-llm-0.2.79.js`) : Apache 2.0, voir `LICENSE-web-llm.txt`. Ne pas passer à 0.2.89 : réponses incohérentes constatées sur GPU NVIDIA.
- Qwen2.5-1.5B-Instruct : Apache 2.0
- Police Archivo : SIL Open Font License 1.1
