# PyDU

Python Disk Usage

# Projet : Analyse de l’encombrement disque

**Université d’Évry / Paris-Saclay — L3 Informatique**  
**Encadrant : Franck Pommereau**

---

## 👥 Groupe Botlane

| Nom | Prénom | Numéro d'étudiant | Nom du groupe | Sujet traité |
|------|---------|------------------|----------------|----------------|
| Ayad | Ilyes | 20222258 | Botlane | Analyse de l’encombrement disque |
| Gomes | Julien | 20231939 | Botlane | Analyse de l’encombrement disque |

---

## 🎯 Objectif du projet

Développer un **outil d’analyse de l’espace disque** permettant de visualiser l’encombrement d’une arborescence sous la forme d’un **fichier HTML interactif** (treemap).  
L’utilisateur pourra explorer les sous-dossiers, zoomer et revenir en arrière pour comprendre quels répertoires occupent le plus d’espace.

---

## 🧩 Fonctionnalités

### 1. Fonctionnalités indispensables (noyau minimal)

| ID | Fonctionnalité | Description | Dépendances |
|----|----------------|-------------|--------------|
| #1 | Parcours récursif d’un répertoire | Exploration complète d’un dossier et ses sous-dossiers | Aucune |
| #2 | Calcul des tailles | Calcule la taille de chaque fichier + additionne les tailles pour les dossiers | #1 |
| #3 | Export JSON de la structure | Enregistre la structure des répertoires et leurs tailles dans un fichier JSON | #2 |
| #4 | Génération du rapport HTML | Crée un fichier HTML avec les données JSON + affichage | #3 |
| #5 | Visualisation interactive (treemap) | Représente l’arborescence sous forme de surface proportionnelle à la taille | #4 |
| #6 | Navigation dans la treemap | Clic pour “zoomer” dans un sous-répertoire et bouton de retour vers le répertoire parent | #5 |

✅ À la fin des fonctionnalités **#1 → #6**, on obtient un outil complet capable d’analyser une arborescence et d’en afficher une **carte interactive** dans notre navigateur.

---

### 2. Fonctionnalités additionnelles

| ID | Fonctionnalité | Description | Dépendances |
|----|----------------|-------------|--------------|
| #7 | Icone de chargement | Affiche en temps réel une icone de chargement | #2 |
| #8 | Bouton “Ouvrir dans l’explorateur” | Ajoute un bouton qui copie le chemin du dossier courant pour l’ouvrir facilement via le gestionnaire de fichiers (voir automatiquement en 1 clic) | #6 |
| #9 | Thème clair/sombre + auto | Permet de basculer entre un thème clair, sombre ou automatique selon le système de l’utilisateur | #4 |
| #10 | Statistiques rapides | Affiche en en-tête des indicateurs tels que : nombre total de fichiers, nombre total de dossiers, plus gros fichier et dossier | #2 |
| #11 | Analyse ciblée (sur répertoire) | Concentre l'analyse de l'encombrement sur un répertoire spécifique | #5 #6 |

---

## 3. Priorisation

| Priorité | Fonctionnalités |
|----------|-----------------|
| **Haute (obligatoire – noyau minimal)** | #1, #2, #3, #4, #5, #6 |
| **Moyenne (fonctionnalités utiles)** | #7, #10, #11 |
| **Faible (confort / esthétique / bonus)** | #8, #9 |

---

## 4. Dépendances

| Fonctionnalité | Dépend de |
|----------------|------------|
| #2 Calcul des tailles | #1 |
| #3 Export JSON | #2 |
| #4 Génération HTML | #3 |
| #5 Treemap interactive | #4 |
| #6 Zoom / retour | #5 |
| #7 Barre de progression | #2 |
| #8 Bouton “Ouvrir dans l’explorateur” | #6 |
| #9 Thème clair/sombre + auto | #4 |
| #10 Statistiques rapides | #2 |
| #11 Analyse ciblée (sur répertoire) | #5 #6 |

---

## 5. Technologies utilisées

- **Python 3.12**
  - Modules standard : `pathlib`, `os`, `argparse`, `json`, `time`, `webbrowser`
- **Web (visualisation)**
  - `HTML5`, `CSS3`, `JavaScript`
  - **D3.js v7** pour la treemap interactive
  - Thème clair/sombre via `prefers-color-scheme` et script JS

---

## 6. Répartition des taches

- **Ilyes**
  - fonction Main (python)
  - Choix du framework CSS et peaufinage (css)
  - Calcul taille dispo + maj ui + reset graphique (js)
  - Calcul tremap + texte intelligent (js)
  - Clique pour zoomer (js)
  - Bouton retour (js)
- **Julien**
  - fonction ParoursDir (python)
  - Outil de formatage (js)
  - Hiérarchie D3 + hiérarchie fichiers/dossier (js)
  - Dessin des blocs (js)
  - Click pour copier (js)
  - Initialisation (js)
---