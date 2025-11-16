# Battleship (GUI) — Projet Python

Jeu de **Bataille navale** en Python avec interface **Tkinter**, entièrement jouable au clic, accompagné de tests **pytest**.

## Prérequis
- Python 3.10+ installé
- Accès graphique (Tkinter est fourni avec Python standard)

## Installation

### Windows (PowerShell)
```powershell
cd <dossier_du_projet>
py -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### macOS / Linux
```bash
cd <dossier_du_projet>
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Lancer le jeu (GUI)
```bash
python -m battleship.gui
```
Fonctionnalités :
- Placement **manuel** des navires avant de commencer.
- Bouton **Orientation** pour basculer Horizontale/Verticale.
- Bouton **Réinitialiser** pour recommencer le placement.
- Bouton **Démarrer la partie** une fois tous les navires posés.
- Deux grilles : à gauche la vôtre (navires visibles), à droite l’ennemie (vos tirs).
- Indicateurs : `X` = touché, `o` = à l’eau, `.` = inconnu, **X barré** = navire **coulé**.
- Tour par tour : vous tirez, puis l’IA tire automatiquement.
- IA améliorée : tir aléatoire, ciblage des voisins après un `HIT`, extension en ligne après deux `HIT` alignés.

## Lancer les tests
```bash
pytest -q
```
Notes :
- Les tests s’exécutent depuis le dossier racine du projet.
- `tests/conftest.py` assure l’import du package `battleship` pendant les tests.
- Les tests GUI sont ignorés automatiquement s’il n’y a pas d’affichage disponible (CI sans DISPLAY).

## Dépannage rapide
- `ModuleNotFoundError: battleship` : lancez `pytest` **depuis le dossier racine** du projet (celui qui contient `battleship/` et `tests/`). Sous PowerShell, vous pouvez aussi faire :
  ```powershell
  $env:PYTHONPATH = (Get-Location).Path
  python -m pytest -q
  ```
- `L’exécution de scripts est désactivée` (Windows) : exécutez avant activation du venv :
  ```powershell
  Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
  ```
- Police/affichage Tkinter : utilisez Python standard (pas une distribution minimaliste).

## Structure
```
battleship/
  __init__.py
  board.py
  ships.py
  game.py
  gui.py
tests/
  conftest.py
  test_board.py
  test_game.py
  test_ai_strategy.py
  test_gui_basic_start.py
README.md
requirements.txt
.gitignore
```

## Commandes utiles
Désactiver l’environnement virtuel :
```bash
deactivate
```
Mettre `pip` à jour :
```bash
python -m pip install --upgrade pip
```

## Licence et usage
Projet pédagogique. Utilisation libre dans le cadre de votre évaluation.
