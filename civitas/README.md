# Civitas — Dashboard de pilotage des services publics avec analyse prédictive

Projet PFA n° 25 · Khadija El Hassani & Hiba Sodqi

Civitas centralise les indicateurs des services municipaux (eau, électricité, gaz, déchets, demandes citoyennes) de **15 villes réelles**. Il **prévoit les prochaines semaines** avec un modèle d'apprentissage automatique développé pour le projet, **classe** chaque période à venir (Bas / Normal / Élevé / Critique), détecte les anomalies et permet de simuler des **scénarios de planification**.

> Toutes les séries sont des **données réelles** publiées en open data. Aucune donnée n'est simulée.

---

## 1. Démarrage rapide

```bash
python -m venv .venv && source .venv/bin/activate      # Windows : .venv\Scripts\activate
pip install -r requirements.txt
python run.py                                          # entraîne les modèles (≈ 30 s) puis démarre
```

Ouvrir **http://localhost:8000**.

| Compte | Identifiant | Mot de passe | Droits |
|---|---|---|---|
| Administrateur | `admin` | `civitas2026` | tout + import, données en direct, réentraînement |
| Agent municipal | `agent` | `agent2026` | consultation, prévisions, scénarios |

Changez-les avant toute mise en ligne : variables `CIVITAS_ADMIN_PASSWORD` et `CIVITAS_SECRET_KEY`, ou `python manage.py add-user LOGIN MOTDEPASSE "Nom" admin`. Supprimez `data/users.json` pour recréer les comptes par défaut.

**Avec Docker :** `docker compose up --build`

**Démo sans serveur (soutenance) :** `python manage.py build-demo` génère `dist/civitas-demo.html`, un fichier unique à ouvrir dans un navigateur (instantané des vraies réponses de l'API).

---

## 2. Données réelles utilisées

| Ville | Services | Fréquence | Période | Source |
|---|---|---|---|---|
| New York | Demandes 311 (total), Propreté & déchets (DSNY), Eau & assainissement (DEP) | hebdomadaire | 2023 → déc. 2026 | NYC Open Data, *311 Service Requests* (erm2-nwe9) |
| Chicago | Demandes 311 | hebdomadaire | 2023 → déc. 2026 | Chicago Data Portal (v6vf-nfxy) |
| San Francisco | Demandes 311 | hebdomadaire | 2023 → déc. 2026 | DataSF, *311 Cases* (vw6y-z8j6) |
| Rouen Normandie | Énergie du service de l'eau (pompage, production) | mensuelle | 2016 → 2022 | Métropole Rouen Normandie, *conso_eau* |
| Rennes Métropole | Déchets collectés, ordures ménagères, collecte sélective | annuelle | 2002 → 2025 | Rennes Métropole, statistiques de collecte |
| Paris, Marseille, Lyon, Toulouse, Nice, Nantes, Montpellier, Strasbourg, Bordeaux, Lille, Rennes, Rouen | Électricité, gaz (tous secteurs) | annuelle | 2011 → 2025 | Agence ORE, consommation par commune |

Le jeu « déchets » a été identifié comme celui de Rennes Métropole : la population 2024 du fichier (473 973 hab.) est exactement celle du rapport annuel déchets 2024 de Rennes Métropole.

**Nettoyage :** relevé négatif de compteur (Rouen) supprimé puis interpolé ; mois incomplets exclus ; années à couverture partielle d'opérateur exclues (Bordeaux gaz avant 2015, Strasbourg avant 2013) ; arrondissements de Paris, Lyon et Marseille agrégés sans double comptage ; seules les semaines ISO complètes sont gardées.

**Données en direct :** pour New York, Chicago et San Francisco, le bouton *Données & modèles → Données en direct* (ou `python manage.py refresh new-york`) télécharge les comptages **quotidiens** à jour depuis l'API Socrata du portail, puis réentraîne les modèles.

**Ajouter une ville (par exemple Casablanca) :** page *Importer des données* : un CSV `date;valeur` suffit. La fréquence est détectée automatiquement, et le modèle global s'applique immédiatement.

---

## 3. Modèles d'apprentissage automatique

### 3.1 Prévision — `CivitasForecaster` (gradient boosting global multi-horizon)
* **Un seul modèle pour toutes les villes et tous les horizons** (1 à 8 semaines) : les variables sont exprimées en *log-ratio du niveau récent* de chaque série, ce qui rend le modèle indépendant de l'échelle (New York ≈ 70 000 demandes/semaine, San Francisco ≈ 16 000) et applicable à une nouvelle ville.
* Variables : 8 retards, tendance, volatilité, même période l'an dernier (ratio saisonnier), saisonnalité (sin/cos de la semaine), mois, **jours fériés** (calendriers US, FR, MA calculés par le projet, Pâques comprise), horizon.
* Algorithme : `HistGradientBoostingRegressor` (perte absolue), 7 820 lignes d'apprentissage.
* **Intervalle de confiance à 80 % par prédiction conforme** (quantiles des résidus calibrés sur une période réservée, par horizon).
* **Sélection automatique par série** : si une méthode de référence fait mieux en test (séries courtes ou bruitées), Civitas l'utilise et l'indique à l'écran.

### 3.2 Classification — `CivitasLevelClassifier` (forêt aléatoire)
Chaque période est étiquetée selon son ratio à la médiane des 13 semaines (12 mois) précédentes : **Bas** < 0,85 ≤ **Normal** < 1,10 ≤ **Élevé** < 1,25 ≤ **Critique**. La forêt aléatoire (300 arbres, classes équilibrées) prédit la probabilité de chaque niveau pour les périodes futures ; ces probabilités alimentent les alertes.

### 3.3 Autres modèles
* **Anomalies** : écart à la médiane glissante normalisé par la MAD (|z| ≥ 3,5).
* **Séries annuelles** : régression robuste de Huber (projection tendancielle) ou référence naïve, selon la meilleure en test.
* **Segmentation K-means** de 24 298 communes françaises selon la part de chaque secteur (résidentiel, tertiaire, industrie, agriculture) dans leur électricité, en 5 profils (silhouette 0,43). Chaque ville reçoit son profil énergétique.

### 3.4 Résultats (test sur les 26 dernières semaines, jamais vues à l'entraînement)

| Série hebdomadaire | **Civitas** | Naïf | Naïf saisonnier |
|---|---|---|---|
| New York — demandes 311 | **4,8 %** | 6,1 % | 6,4 % |
| New York — propreté (DSNY) | **6,2 %** | 12,7 % | 11,8 % |
| New York — eau (DEP) | **8,3 %** | 20,2 % | 17,5 % |
| Chicago — demandes 311 | **7,8 %** | 12,9 % | 8,0 % |
| San Francisco — demandes 311 | **3,7 %** | 6,3 % | 9,9 % |
| **Global (MAPE)** | **6,2 %** | 11,6 % | 10,7 % |

* Couverture réelle de l'intervalle à 80 % : **94 %** (prudent).
* Classification : **F1 macro 0,47** contre 0,33 pour la persistance et 0,22 pour « toujours Normal » ; exactitude 71 %.
* Séries mensuelles de Rouen : extrait de 339 lignes, relevés irréguliers. Le modèle ne bat pas les références : Civitas sélectionne alors la moyenne mobile ou le naïf. Les limites sont documentées plutôt que masquées.
* Séries annuelles : MAPE 6,1 % après sélection par série (7,6 % tendance seule, 7,3 % naïf seul).

Le détail complet est dans `reports/metrics.json` et sur la page *Données & modèles*.

---

## 4. Fonctionnalités de l'interface

* **Accueil** (fidèle à la maquette) : indicateurs clés avec variation et courbe, activité des services, carte de la ville, raccourcis, alertes récentes, prévisions IA, panneau « ville plus verte » calculé sur les données réelles.
* **Changement de ville** : sélecteur en haut, recherche, ou carte mondiale.
* **Prévisions IA** : horizon réglable (4/8/12 semaines, 3/6/12 mois, 1-3 ans), intervalle, niveau prévu et probabilités, export CSV.
* **Classification & alertes** : niveaux observés et prévus, matrice de confusion, anomalies, alertes.
* **Scénarios** : variation de la demande, événement (tempête, canicule, grève, fêtes…), capacité des équipes, puis suggestions. **Aide à la décision uniquement : aucune décision publique n'est automatisée** (exigence de la fiche).
* **Données & modèles** : protocole, comparaison aux références, importance des variables, profils K-means, sources ; réentraînement et données en direct (admin).
* **Importer des données** (admin) et **Mon compte**.

---

## 5. Architecture

```
civitas/
├── run.py, manage.py            lancement & administration
├── backend/app/
│   ├── main.py                  API FastAPI (+ sert l'interface)
│   ├── auth.py                  comptes PBKDF2 + jetons signés HMAC, rôles admin/agent
│   ├── cities.py                registre des villes et services
│   ├── data.py                  chargement, nettoyage, jours fériés
│   ├── live.py                  rafraîchissement Socrata (quotidien)
│   ├── importer.py              import CSV d'une nouvelle ville
│   ├── services.py              logique métier (prévisions, niveaux, alertes, scénarios)
│   └── ml/  features.py · models.py · training.py · profiles.py
├── frontend/                    HTML/CSS/JS + Apache ECharts + Leaflet (embarqués, fonctionne hors ligne)
├── data/raw · data/processed    données réelles
├── scripts/extract_ore.py       extraction depuis l'archive ORE (3,7 M lignes)
├── scripts/build_demo.py        démo autonome
├── reports/metrics.json         résultats d'évaluation
└── tests/                       21 tests pytest
```

**API** (documentation interactive sur `/docs`) : `POST /api/auth/login`, `GET /api/cities`, `GET /api/cities/{ville}`, `GET /api/cities/{ville}/services/{service}?horizon=8`, `GET /api/cities/{ville}/alerts`, `POST /api/scenario`, `GET /api/export/{ville}/{service}.csv`, `GET /api/models/report`, `POST /api/admin/retrain | refresh/{ville} | import`.

**Tests :** `python -m pytest -q`

### Correspondance avec la fiche du sujet 25

| Demandé | Réalisé |
|---|---|
| KPI municipaux + prévision d'un service | 37 séries réelles, 15 villes, prévision de toutes les séries |
| Scénarios de planification | page Scénarios (capacité, événements, suggestions) |
| FastAPI, scikit-learn, statsmodels/Prophet | FastAPI + scikit-learn (modèle maison) ; Prophet remplacé par un modèle global évalué |
| Apache ECharts | ECharts pour tous les graphiques |
| Baseline + MAE + couverture KPI | 3 références, MAE/MAPE, couverture d'intervalle, F1 |
| Séparation train/test, analyse d'erreurs | backtest temporel, erreurs par horizon et par série |
| Ne pas automatiser de décisions publiques | suggestions seulement, avertissement explicite |
| Contrôle d'accès, tests | rôles admin/agent, jetons signés, 21 tests pytest |
| Docker | Dockerfile + docker-compose |

Pistes : remplacer le stockage CSV par PostgreSQL et le frontend par Angular si le jury l'exige (l'API reste identique), ajouter Grafana sur `/api/health`, intégrer la météo comme variable explicative.
