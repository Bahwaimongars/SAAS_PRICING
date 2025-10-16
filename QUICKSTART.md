# 🚀 Quick Start Guide

## Installation en 3 minutes

### 1. Installation des dépendances

```bash
# Créer un environnement virtuel
python -m venv venv

# Activer (Windows)
venv\Scripts\activate

# Installer les packages
pip install -r requirements.txt
```

### 2. Premier lancement

```bash
python main.py start
```

### 3. Répondre aux questions

Le système vous posera des questions sur :
- Votre produit
- Vos concurrents
- Vos coûts
- Vos objectifs

**Durée : 30-45 minutes**

## 📋 Exemple de session

### Agent 1 - Competitive Intelligence
```
Q: Quel est le nom de votre produit SaaS ?
A: TaskFlow

Q: Décrivez en une phrase ce que fait votre produit
A: Outil de gestion de tâches pour équipes agiles

Q: Listez 5 à 10 concurrents directs
A: Asana, Monday, Trello, ClickUp, Notion

# Pour chaque concurrent, entrez les prix manuellement
# (Le scraping automatique sera ajouté dans v2.0)
```

### Agent 2 - Target Audience
```
Q: Qui sont vos clients cibles ?
A: 1,2,3 (Freelances, Petites équipes, PME)

Q: Pour les Freelances, quel problème résolvez-vous ?
A: Organisation chaotique des tâches

Q: Temps économisé par semaine ?
A: 5 heures
```

### Agent 3 - Cost Analysis
```
Q: Coût mensuel d'infrastructure cloud (€)
A: 500

Q: Nombre de personnes dans votre équipe ?
A: 3

Q: Salaire mensuel moyen par personne (€)
A: 4000
```

### Agents 4-7
Continuez à répondre aux questions...

## 📊 Résultat

À la fin, ouvrez :
```
output/pricing_dashboard.html
```

Vous verrez :
- ✅ 3-5 plans de pricing optimisés
- ✅ Projections MRR/ARR sur 12 mois
- ✅ Analyse concurrentielle
- ✅ Stratégie de test A/B
- ✅ Plan d'action sur 10 semaines

## 💡 Commandes utiles

```bash
# Voir votre progression
python main.py status

# Reprendre une session interrompue
python main.py resume

# Lancer un agent spécifique
python main.py run-agent 5

# Recommencer
python main.py reset
```

## ❓ Besoin d'aide ?

Consultez le [README.md](README.md) complet pour :
- Documentation détaillée
- Dépannage
- Personnalisation
- Exemples avancés

## 🎯 Conseil

**Préparez avant de commencer :**
1. Liste de 5-10 concurrents
2. Leurs prix (visitez leurs sites)
3. Vos coûts mensuels (approximatifs OK)
4. Votre objectif de croissance

Cela accélérera le processus !

---

**Prêt ? Lancez : `python main.py start`** 🚀
