# 🚀 Pricing Strategy AI Agents

Un système de 7 agents IA séquentiels pour optimiser le pricing de votre produit SaaS.

## 📋 Vue d'ensemble

Ce système vous guide à travers une analyse complète pour déterminer le pricing optimal de votre SaaS :

1. **Agent 1 - Competitive Intelligence** : Analyse de vos concurrents
2. **Agent 2 - Target Audience** : Définition de vos segments clients
3. **Agent 3 - Cost Analysis** : Calcul de vos coûts et marges
4. **Agent 4 - Financial Modeling** : Projections financières
5. **Agent 5 - Pricing Optimization** : Structure tarifaire optimale
6. **Agent 6 - A/B Testing** : Stratégie de validation
7. **Agent 7 - Presentation** : Dashboard et rapports

## 🎯 Résultat Final

À la fin, vous obtiendrez :
- ✅ Une structure de pricing optimisée (3-5 plans)
- ✅ Des projections financières sur 12 mois
- ✅ Une stratégie de test A/B
- ✅ Un dashboard HTML interactif
- ✅ Des recommandations actionnables

## 🛠️ Installation

### Prérequis
- Python 3.10+
- pip

### Installation des dépendances

```bash
# 1. Créer un environnement virtuel (recommandé)
python -m venv venv

# Activer l'environnement
# Windows:
venv\\Scripts\\activate
# Mac/Linux:
source venv/bin/activate

# 2. Installer les dépendances
pip install -r requirements.txt

# 3. Installer Playwright (pour le scraping)
playwright install
```

### Configuration

```bash
# Copier le fichier d'exemple
cp .env.example .env

# Éditer .env avec vos clés API si nécessaire
# (optionnel pour la version MVP)
```

## 🚀 Utilisation

### Démarrage complet

Lancez l'analyse complète (environ 30-45 minutes) :

```bash
python main.py start
```

### Commandes disponibles

```bash
# Voir le statut actuel
python main.py status

# Reprendre où vous vous êtes arrêté
python main.py resume

# Lancer un agent spécifique (1-7)
python main.py run-agent 3

# Exporter les résultats
python main.py export --format html

# Recommencer à zéro
python main.py reset

# Afficher les informations
python main.py info

# Aide
python main.py --help
```

## 📊 Workflow

### Étape par étape

1. **Lancement** : `python main.py start`

2. **Agent 1** : Répondez aux questions sur vos concurrents
   - Nom du produit
   - Description
   - Liste de 5-10 concurrents
   - Données de pricing (manuelles pour MVP)

3. **Agent 2** : Définissez vos segments cibles
   - Clients cibles (Freelances, PME, Entreprises)
   - Problèmes résolus
   - Valeur délivrée
   - ROI estimé

4. **Agent 3** : Analysez vos coûts
   - Coûts d'infrastructure
   - Coûts d'API
   - Salaires équipe
   - Coûts de support

5. **Agent 4** : Projections financières
   - Clients initiaux
   - Taux de croissance
   - Distribution entre les plans
   - CAC et LTV

6. **Agent 5** : Optimisation du pricing
   - Stratégie (penetration, value-based, competitive)
   - Nombre de plans
   - Freemium ou non
   - Réductions annuelles

7. **Agent 6** : Stratégie de test
   - Nombre de variantes
   - Durée du test
   - Métriques à suivre

8. **Agent 7** : Génération automatique
   - Dashboard HTML interactif
   - Rapport Markdown
   - Export des données

## 📁 Structure du projet

```
SAAS_PRICING/
├── agents/
│   ├── agent_1_competitive.py      # Competitive Intelligence
│   ├── agent_2_targeting.py        # Target Audience
│   ├── agent_3_costs.py            # Cost Analysis
│   ├── agent_4_modeling.py         # Financial Modeling
│   ├── agent_5_optimization.py     # Pricing Optimization
│   ├── agent_6_testing.py          # A/B Testing Strategy
│   └── agent_7_presentation.py     # Dashboard Generator
│
├── shared/
│   ├── data_store.py               # Central data management
│   ├── validators.py               # Input validation
│   ├── calculators.py              # Financial calculations
│   ├── scrapers.py                 # Web scraping utilities
│   └── visualizations.py           # Chart generation
│
├── output/
│   ├── pricing_dashboard.html      # 📊 Dashboard interactif
│   ├── pricing_data.json           # Données complètes
│   └── pricing_tables.csv          # Tableaux exportables
│
├── main.py                         # CLI entry point
├── pricing_data.json               # Document central (généré)
├── requirements.txt                # Dépendances Python
├── .env.example                    # Configuration exemple
└── README.md                       # Ce fichier
```

## 💾 Données sauvegardées

Toutes vos réponses sont automatiquement sauvegardées dans `pricing_data.json`.

### Structure des données

```json
{
  "project_info": {
    "product_name": "...",
    "product_description": "...",
    "category": "..."
  },
  "competitive_analysis": {...},
  "segmentation": {...},
  "cost_analysis": {...},
  "financial_modeling": {...},
  "optimization": {...},
  "testing": {...},
  "metadata": {
    "agents_completed": [1, 2, 3, 4, 5, 6, 7]
  }
}
```

## 🎨 Dashboard HTML

Le dashboard généré inclut :

- **Executive Summary** : KPIs clés en un coup d'œil
- **Pricing Cards** : Visualisation de votre structure tarifaire
- **Market Analysis** : Comparaison avec la concurrence
- **Financial Projections** : Graphiques MRR/ARR sur 12 mois
- **Testing Strategy** : Plan d'A/B test détaillé
- **Action Plan** : Roadmap d'implémentation sur 10 semaines

Ouvrez `output/pricing_dashboard.html` dans votre navigateur.

## 🔧 Personnalisation

### Modifier les agents

Chaque agent est indépendant dans `agents/`. Vous pouvez :
- Ajouter des questions
- Modifier les calculs
- Personnaliser les outputs

### Ajouter des visualisations

Éditez `shared/visualizations.py` pour créer de nouveaux graphiques.

### Changer le style du dashboard

Le dashboard utilise Tailwind CSS via CDN. Modifiez les classes dans `agent_7_presentation.py`.

## 📝 Exemples d'utilisation

### Cas 1 : Startup en phase de lancement

```bash
# Première utilisation
python main.py start

# Répondez aux questions
# ✓ Agent 1-7 complétés

# Consultez le résultat
# Ouvrir output/pricing_dashboard.html
```

### Cas 2 : Révision de pricing existant

```bash
# Lancer l'analyse
python main.py start

# Comparer avec votre pricing actuel
# Identifier les opportunités d'optimisation
```

### Cas 3 : Préparation levée de fonds

```bash
# Analyse complète
python main.py start

# Sélectionner audience "Investisseurs"
# Dashboard orienté métriques clés
```

## 🐛 Dépannage

### Erreur d'import

```bash
# Vérifier que l'environnement virtuel est activé
which python  # Devrait pointer vers venv/bin/python

# Réinstaller les dépendances
pip install -r requirements.txt
```

### Données corrompues

```bash
# Réinitialiser complètement
python main.py reset

# Ou supprimer manuellement
rm pricing_data.json
```

### Agent qui plante

```bash
# Relancer l'agent spécifique
python main.py run-agent 3

# Ou reprendre depuis le dernier checkpoint
python main.py resume
```

## 🚀 Roadmap

### Version actuelle (v1.0 - MVP)
- ✅ 7 agents fonctionnels
- ✅ Collecte manuelle des données concurrents
- ✅ Dashboard HTML basique
- ✅ Exports JSON/CSV

### Version future (v2.0)
- ⏳ Scraping automatique avec Playwright
- ⏳ Intégration API Claude pour analyse avancée
- ⏳ Génération PDF des rapports
- ⏳ Graphiques interactifs Plotly
- ⏳ Mode comparaison de scénarios
- ⏳ Export PowerPoint

## 📚 Ressources

### Documentation
- [PRD.md](PRD.md) - Spécifications complètes du système

### Support
- 🐛 Bugs : Ouvrez une issue
- 💡 Suggestions : Pull requests bienvenues
- 📧 Contact : Voir CONTRIBUTING.md

## 📄 Licence

MIT License - Libre d'utilisation pour vos projets commerciaux.

## 🙏 Crédits

Développé avec :
- Python 3.10+
- Click (CLI)
- Playwright (Scraping)
- Plotly (Visualisations)
- Tailwind CSS (Dashboard)

## 🎯 Quick Start (TL;DR)

```bash
# Installation rapide
pip install -r requirements.txt

# Lancement
python main.py start

# Résultat
open output/pricing_dashboard.html
```

**Durée totale : 30-45 minutes**

---

Made with ❤️ for SaaS founders

Version 1.0.0 - Janvier 2025
