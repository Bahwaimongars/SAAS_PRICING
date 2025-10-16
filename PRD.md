# PRD - Système d'Agents IA pour Optimisation du Pricing SaaS

## 1. Vue d'ensemble

### 1.1 Objectif du projet
Créer un système d'agents conversationnels séquentiels qui guident l'utilisateur dans la définition du pricing optimal pour son produit SaaS. Chaque agent collecte des informations spécifiques, alimente un document central, et le dernier agent génère une présentation complète.

### 1.2 Workflow général
```
Utilisateur → Agent 1 (Questions + Collecte) → Document Central ✓
         ↓
Agent 2 (Questions + Analyse) → Document Central ✓
         ↓
Agent 3 (Questions + Calculs) → Document Central ✓
         ↓
Agent 4 (Modélisation) → Document Central ✓
         ↓
Agent 5 (Optimisation) → Document Central ✓
         ↓
Agent 6 (Simulation) → Document Central ✓
         ↓
Agent 7 (Présentation Finale) → Lecture Document → Génération Dashboard
```

---

## 2. Architecture du système

### 2.1 Document Central
**Format :** JSON structuré stocké dans `pricing_data.json`

**Structure :**
```json
{
  "project_info": {},
  "competitive_analysis": {},
  "cost_analysis": {},
  "financial_modeling": {},
  "segmentation": {},
  "testing_plan": {},
  "final_recommendations": {},
  "metadata": {
    "created_at": "",
    "updated_at": "",
    "agents_completed": []
  }
}
```

### 2.2 Stack technique
- **Language :** Python 3.10+
- **CLI Framework :** Click ou Typer
- **Scraping :** Playwright + BeautifulSoup4
- **Data Storage :** SQLite + JSON
- **LLM Integration :** API Claude (Anthropic)
- **Visualisation :** Plotly ou Recharts (HTML/JS)
- **Reporting :** Markdown + HTML/CSS

---

## 3. Spécifications détaillées des agents

---

## AGENT 1 : Competitive Intelligence Agent

### 3.1 Objectif
Collecter et analyser les informations sur les concurrents directs et indirects.

### 3.2 Questions posées à l'utilisateur

1. **"Quel est le nom de votre produit SaaS ?"**
   - Type : Texte libre
   - Validation : Non vide
   - Stockage : `project_info.product_name`

2. **"Décrivez en une phrase ce que fait votre produit ?"**
   - Type : Texte libre (max 200 caractères)
   - Stockage : `project_info.product_description`

3. **"Quelle est votre catégorie de SaaS ? (ex: CRM, Project Management, Analytics, etc.)"**
   - Type : Texte libre ou liste prédéfinie
   - Stockage : `project_info.category`

4. **"Listez 5 à 10 concurrents directs (noms ou URLs de leurs pages pricing)"**
   - Type : Liste séparée par des virgules
   - Validation : Au moins 3 concurrents
   - Stockage : `competitive_analysis.competitors_list`

5. **"Voulez-vous inclure des concurrents indirects ? (O/N)"**
   - Si Oui : "Listez 3-5 concurrents indirects"
   - Stockage : `competitive_analysis.indirect_competitors`

6. **"Avez-vous des URLs spécifiques de pages pricing à analyser ? (optionnel)"**
   - Type : Liste d'URLs
   - Stockage : `competitive_analysis.pricing_urls`

### 3.3 Processus d'exécution

1. **Phase de collecte**
   - Parse les réponses utilisateur
   - Valide les URLs fournies
   - Si URLs manquantes : recherche automatique via Google Search API ou SerpAPI

2. **Phase de scraping**
   - Utilise Playwright en mode headless
   - Pour chaque concurrent :
     - Visite la page pricing
     - Extrait : plans, prix, features, période (mois/an)
     - Capture screenshot pour référence
     - Gère les cas d'erreur (captcha, 404, etc.)

3. **Phase de normalisation**
   - Convertit tous les prix en EUR/mois
   - Standardise les noms de plans (Basic/Pro/Enterprise)
   - Identifie les features communes
   - Détecte le type de pricing (per-user, flat, usage-based)

4. **Phase d'analyse**
   - Calcule les statistiques :
     - Prix moyen par segment
     - Prix médian
     - Écart-type
     - Min/Max
   - Identifie les patterns :
     - Stratégie freemium (%)
     - Offre d'essai gratuit (%)
     - Nombre moyen de plans

### 3.4 Données stockées dans le Document Central

```json
{
  "competitive_analysis": {
    "competitors": [
      {
        "name": "Competitor A",
        "url": "https://...",
        "plans": [
          {
            "name": "Basic",
            "price_monthly": 29,
            "price_yearly": 290,
            "features": ["feature1", "feature2"],
            "user_limit": 5
          }
        ],
        "pricing_model": "per_user",
        "has_free_trial": true,
        "trial_duration_days": 14
      }
    ],
    "market_analysis": {
      "average_price_basic": 25,
      "average_price_pro": 79,
      "average_price_enterprise": 299,
      "freemium_percentage": 40,
      "common_features": ["feature1", "feature2"],
      "pricing_strategies": {
        "per_user": 60,
        "flat_rate": 30,
        "usage_based": 10
      }
    },
    "scraped_at": "2025-10-10T10:00:00Z"
  }
}
```

### 3.5 Output utilisateur
```
✓ Agent 1 terminé
📊 10 concurrents analysés
💰 Prix moyen détecté : 79€/mois (plan Pro)
📈 60% utilisent un pricing per-user
🎁 70% offrent un essai gratuit de 14 jours

→ Données sauvegardées dans pricing_data.json
→ Prêt à lancer l'Agent 2
```

---

## AGENT 2 : Target Audience & Value Proposition Agent

### 3.6 Objectif
Définir précisément les segments de clientèle et la valeur perçue du produit.

### 3.7 Questions posées à l'utilisateur

1. **"Qui sont vos clients cibles principaux ?"**
   - Options : 
     - Freelances / Indépendants
     - Petites équipes (2-10)
     - PME (11-50)
     - Entreprises (51-200)
     - Grandes entreprises (200+)
   - Type : Multi-choix
   - Stockage : `segmentation.target_segments`

2. **"Pour chaque segment sélectionné, quel problème majeur résolvez-vous ?"**
   - Type : Texte libre par segment
   - Stockage : `segmentation.problems_solved`

3. **"Quelle est la valeur mesurable que vous apportez ? (gain de temps, économies, revenus générés, etc.)"**
   - Type : Texte libre avec invites :
     - "Combien de temps économisez-vous par semaine ?"
     - "Combien d'argent faites-vous gagner/économiser ?"
     - "Quelle métrique améliorez-vous ? (ex: +30% conversions)"
   - Stockage : `segmentation.value_proposition`

4. **"Quel est le ROI estimé pour vos clients après 6 mois d'utilisation ?"**
   - Type : Choix ou saisie libre
     - 2x l'investissement
     - 5x l'investissement
     - 10x+ l'investissement
     - Je ne sais pas encore
   - Stockage : `segmentation.estimated_roi`

5. **"Quelles sont vos 3-5 fonctionnalités clés qui différencient votre produit ?"**
   - Type : Liste
   - Stockage : `segmentation.key_differentiators`

6. **"Y a-t-il des fonctionnalités premium que vous pourriez réserver aux plans supérieurs ?"**
   - Type : Liste
   - Stockage : `segmentation.premium_features`

7. **"Quel est le profil de décideur pour chaque segment ?"**
   - Exemples : Fondateur, VP Marketing, CTO, etc.
   - Stockage : `segmentation.decision_makers`

8. **"Quelle est la maturité de vos segments cibles avec les outils SaaS ?"**
   - Options : Débutant, Intermédiaire, Expert
   - Stockage : `segmentation.technical_maturity`

### 3.8 Processus d'exécution

1. **Phase d'analyse de valeur**
   - Calcule le Value-Based Pricing potentiel
   - Formule : `Prix max = (Valeur générée × % capture) / 12 mois`
   - Exemple : Si économie de 10k€/an → Prix max ≈ 200-400€/mois

2. **Phase de segmentation**
   - Crée des personas détaillés
   - Associe willingness-to-pay par segment
   - Map features → segments

3. **Phase de positionnement**
   - Analyse : Premium vs Volume vs Valeur
   - Recommandation stratégique

### 3.9 Données stockées

```json
{
  "segmentation": {
    "target_segments": [
      {
        "name": "Freelances",
        "size": "individual",
        "problems": ["Problem A", "Problem B"],
        "value_delivered": "Économise 10h/semaine",
        "value_in_euros": 400,
        "willingness_to_pay": {
          "min": 19,
          "optimal": 29,
          "max": 49
        },
        "decision_maker": "Fondateur",
        "technical_maturity": "intermediate"
      }
    ],
    "value_proposition": {
      "core_value": "Automatise X pour gagner Y",
      "measurable_impact": "30% gain productivité",
      "roi_multiplier": 5
    },
    "feature_mapping": {
      "core_features": ["f1", "f2"],
      "premium_features": ["f3", "f4"],
      "enterprise_features": ["f5"]
    }
  }
}
```

### 3.10 Output utilisateur
```
✓ Agent 2 terminé
👥 3 segments identifiés : Freelances, PME, Entreprises
💎 Valeur estimée : 2 400€/an par client (PME)
🎯 Willingness to pay : 29€ (Freelances) → 299€ (Entreprises)

→ Prêt à lancer l'Agent 3
```

---

## AGENT 3 : Cost Analysis Agent

### 3.11 Objectif
Calculer les coûts réels (fixes et variables) pour déterminer les seuils de rentabilité.

### 3.12 Questions posées à l'utilisateur

1. **"Quel est votre coût mensuel d'infrastructure cloud ? (serveurs, base de données, CDN)"**
   - Type : Numérique (€)
   - Exemples affichés : AWS, GCP, Azure
   - Stockage : `cost_analysis.infrastructure.fixed_monthly`

2. **"Ce coût évolue-t-il avec le nombre d'utilisateurs ?"**
   - Si Oui : "Quel est le coût additionnel par tranche de 100 utilisateurs ?"
   - Stockage : `cost_analysis.infrastructure.variable_per_100_users`

3. **"Utilisez-vous des APIs payantes ? (OpenAI, Stripe, SendGrid, etc.)"**
   - Si Oui : Pour chaque API :
     - "Nom de l'API ?"
     - "Coût par requête ou par utilisateur ?"
     - "Volume mensuel estimé ?"
   - Stockage : `cost_analysis.api_costs[]`

4. **"Combien de personnes dans votre équipe ?"**
   - Type : Numérique
   - Rôles : Dev, Support, Marketing, Admin
   - Stockage : `cost_analysis.team.headcount`

5. **"Quel est le salaire mensuel moyen par rôle ? (optionnel, pour calcul complet)"**
   - Type : Numérique par rôle
   - Stockage : `cost_analysis.team.salaries`

6. **"Combien de temps support estimez-vous par client/mois ?"**
   - Type : Heures
   - Par segment si différent
   - Stockage : `cost_analysis.support.hours_per_client`

7. **"Avez-vous d'autres coûts récurrents ? (licences outils, marketing, etc.)"**
   - Type : Liste avec montants
   - Stockage : `cost_analysis.other_costs[]`

8. **"Quel est votre taux de churn mensuel estimé ? (si connu)"**
   - Type : Pourcentage
   - Défaut : 5% si inconnu
   - Stockage : `cost_analysis.churn_rate`

### 3.13 Processus d'exécution

1. **Calcul des coûts fixes mensuels**
   ```
   Fixed = Infrastructure + Salaires + Licences + Marketing
   ```

2. **Calcul des coûts variables par utilisateur**
   ```
   Variable = (API costs + Support hours × taux horaire) / nb_users
   ```

3. **Calcul du seuil de rentabilité**
   ```
   Break-even users = Fixed_costs / (Prix - Variable_cost)
   ```

4. **Calcul des marges cibles**
   - SaaS standard : 70-80% de marge brute
   - Calcul : `Prix minimum = Variable_cost × 4`

5. **Projection de scalabilité**
   - Coût par user à 100, 500, 1000, 5000 utilisateurs
   - Identification des points de rupture

### 3.14 Données stockées

```json
{
  "cost_analysis": {
    "fixed_costs_monthly": {
      "infrastructure": 500,
      "team_salaries": 15000,
      "tools_licenses": 300,
      "marketing": 2000,
      "total": 17800
    },
    "variable_costs_per_user": {
      "api_openai": 0.5,
      "api_stripe": 0.1,
      "support_time": 2.0,
      "infrastructure_variable": 0.3,
      "total": 2.9
    },
    "breakeven_analysis": {
      "at_29_eur": 673,
      "at_49_eur": 387,
      "at_99_eur": 186
    },
    "margin_targets": {
      "minimum_price_for_70_margin": 9.67,
      "recommended_price_for_80_margin": 14.5
    },
    "scalability": [
      {
        "users": 100,
        "cost_per_user": 180.9,
        "profitable": false
      },
      {
        "users": 500,
        "cost_per_user": 38.5,
        "profitable": true
      }
    ]
  }
}
```

### 3.15 Output utilisateur
```
✓ Agent 3 terminé
💰 Coûts fixes : 17 800€/mois
📊 Coût variable : 2.90€/user
⚖️ Prix minimum pour 70% marge : 9.67€
🎯 Seuil de rentabilité à 49€ : 387 clients
⚠️ Attention : Non rentable avec moins de 200 clients

→ Prêt à lancer l'Agent 4
```

---

## AGENT 4 : Financial Modeling Agent

### 3.16 Objectif
Créer des projections financières avec différents scénarios de pricing.

### 3.17 Questions posées à l'utilisateur

1. **"Combien de clients espérez-vous acquérir le premier mois ?"**
   - Type : Numérique
   - Stockage : `financial_modeling.initial_customers`

2. **"Quel est votre taux de croissance mensuel espéré ? (%)"**
   - Type : Pourcentage
   - Exemples : 10% (conservateur), 20% (optimiste), 30% (agressif)
   - Stockage : `financial_modeling.growth_rate`

3. **"Sur combien de mois voulez-vous projeter ?"**
   - Type : Numérique (défaut : 12)
   - Stockage : `financial_modeling.projection_months`

4. **"Quelle distribution de clients prévoyez-vous entre vos plans ?"**
   - Exemple : 50% Basic, 30% Pro, 15% Business, 5% Enterprise
   - Type : Pourcentages qui somment à 100%
   - Stockage : `financial_modeling.plan_distribution`

5. **"Avez-vous un budget marketing mensuel défini ?"**
   - Type : Numérique (€)
   - Stockage : `financial_modeling.marketing_budget`

6. **"Quel est votre CAC (Coût d'Acquisition Client) estimé ?"**
   - Type : Numérique (€)
   - Si inconnu : calculé à partir du budget / clients acquis
   - Stockage : `financial_modeling.cac`

7. **"Quelle est votre durée de vie client moyenne estimée ? (en mois)"**
   - Type : Numérique
   - Défaut : 24 mois si inconnu
   - Stockage : `financial_modeling.avg_lifetime_months`

### 3.18 Processus d'exécution

1. **Génération de scénarios**
   - Scénario 1 : Prix bas (volume)
   - Scénario 2 : Prix moyen (équilibré)
   - Scénario 3 : Prix élevé (premium)
   - Scénario 4 : Basé sur la concurrence
   - Scénario 5 : Basé sur la valeur

2. **Pour chaque scénario, calcul :**
   - MRR (Monthly Recurring Revenue)
   - ARR (Annual Recurring Revenue)
   - Churn impact
   - LTV (Lifetime Value)
   - CAC/LTV ratio
   - Runway (combien de mois avant rentabilité)
   - Break-even month

3. **Analyse de sensibilité**
   - Impact d'une variation de ±10% du prix
   - Impact d'une variation de ±20% du taux de conversion
   - Impact du churn (+2%, -2%)

4. **Recommandations**
   - Classement des scénarios par :
     - Rentabilité rapide
     - Croissance maximale
     - Équilibre risque/rendement

### 3.19 Données stockées

```json
{
  "financial_modeling": {
    "assumptions": {
      "initial_customers": 50,
      "growth_rate": 0.15,
      "churn_rate": 0.05,
      "cac": 150,
      "avg_lifetime_months": 24,
      "plan_distribution": {
        "basic": 0.5,
        "pro": 0.3,
        "business": 0.15,
        "enterprise": 0.05
      }
    },
    "scenarios": [
      {
        "name": "Volume Strategy",
        "pricing": {
          "basic": 19,
          "pro": 49,
          "business": 99,
          "enterprise": 299
        },
        "projections": [
          {
            "month": 1,
            "customers": 50,
            "mrr": 2450,
            "arr": 29400,
            "ltv": 1176,
            "cac_ltv_ratio": 7.84,
            "cumulative_profit": -15000
          }
        ],
        "breakeven_month": 8,
        "year_1_revenue": 89000,
        "year_1_profit": 12000
      }
    ],
    "sensitivity_analysis": {
      "price_variation": {
        "minus_10_percent": -18000,
        "plus_10_percent": 24000
      }
    },
    "recommended_scenario": "Volume Strategy"
  }
}
```

### 3.20 Output utilisateur
```
✓ Agent 4 terminé
📈 5 scénarios modélisés sur 12 mois
🏆 Scénario recommandé : "Équilibré"
   → MRR mois 12 : 15 450€
   → Break-even : mois 7
   → CAC/LTV : 1:8 (excellent)
💡 Sensibilité : +10% prix = +24k€ revenus annuels

→ Prêt à lancer l'Agent 5
```

---

## AGENT 5 : Pricing Optimization Agent

### 3.21 Objectif
Affiner le pricing par segment et optimiser la structure tarifaire.

### 3.22 Questions posées à l'utilisateur

1. **"Voulez-vous offrir un plan gratuit (freemium) ?"**
   - Type : Oui/Non
   - Si Oui : "Quelles limitations ? (utilisateurs, features, usage)"
   - Stockage : `optimization.freemium`

2. **"Quelle est votre stratégie de pricing préférée ?"**
   - Options :
     - Penetration pricing (prix bas pour acquérir rapidement)
     - Value-based pricing (basé sur la valeur délivrée)
     - Competitive pricing (aligné sur concurrence)
     - Premium pricing (positionnement haut de gamme)
   - Stockage : `optimization.pricing_strategy`

3. **"Combien de plans tarifaires voulez-vous proposer ?"**
   - Type : Numérique (recommandé : 3-4)
   - Stockage : `optimization.number_of_plans`

4. **"Voulez-vous un pricing par utilisateur ou forfaitaire ?"**
   - Options : Per-user, Per-team, Flat rate, Usage-based, Hybride
   - Stockage : `optimization.pricing_model`

5. **"Offrez-vous une réduction pour l'abonnement annuel ?"**
   - Type : Oui/Non
   - Si Oui : "Quel pourcentage ? (standard : 15-20%)"
   - Stockage : `optimization.annual_discount`

6. **"Voulez-vous appliquer des tactiques psychologiques de pricing ?"**
   - Exemples affichés :
     - Charm pricing (29€ au lieu de 30€)
     - Anchoring (plan cher pour valoriser le médian)
     - Decoy effect (plan intermédiaire plus attractif)
   - Type : Multi-choix
   - Stockage : `optimization.psychological_tactics`

### 3.23 Processus d'exécution

1. **Optimisation par segment**
   - Pour chaque persona défini (Agent 2)
   - Calcul du prix optimal :
     ```
     Prix_optimal = min(
       Willingness_to_pay,
       Value_delivered × 0.3,
       Concurrent_price × 0.9
     )
     ```

2. **Création de la structure de plans**
   - Plan 1 (Entry) : 
     - Prix : WTP minimum du segment bas
     - Features : Core features seulement
     - Limite utilisateurs si applicable
   
   - Plan 2 (Standard) : 
     - Prix : WTP optimal segment moyen
     - Features : Core + quelques premium
     - Le plus populaire (anchoring)
   
   - Plan 3 (Premium) :
     - Prix : WTP maximum segment haut
     - Features : All inclusive
     - Support prioritaire
   
   - Plan 4 (Enterprise - optionnel) :
     - Prix : Custom (sur devis)
     - Features : Custom + onboarding
     - SLA, account manager

3. **Application des tactiques psychologiques**
   - Si charm pricing activé : 29, 49, 99 au lieu de 30, 50, 100
   - Mise en avant du plan recommandé (badge "Most Popular")
   - Affichage de l'économie annuelle

4. **Calcul du Good-Better-Best ratio**
   - Vérification : Prix Plan 2 ≈ 2-3× Prix Plan 1
   - Vérification : Prix Plan 3 ≈ 2× Prix Plan 2

5. **Optimisation finale**
   - Test contre contraintes :
     - Respect des marges minimales (Agent 3)
     - Compétitivité (Agent 1)
     - Alignement valeur (Agent 2)
   - Ajustements si nécessaire

### 3.24 Données stockées

```json
{
  "optimization": {
    "pricing_strategy": "value_based",
    "pricing_model": "per_user",
    "number_of_plans": 4,
    "freemium": {
      "enabled": true,
      "limitations": {
        "max_users": 2,
        "features": ["core_feature_1"],
        "monthly_usage": 100
      }
    },
    "annual_discount": 0.20,
    "psychological_tactics": ["charm_pricing", "anchoring"],
    "final_pricing_structure": {
      "plans": [
        {
          "name": "Free",
          "price_monthly": 0,
          "price_yearly": 0,
          "target_segment": "Trial / Very small teams",
          "features_included": ["f1", "f2"],
          "limitations": "2 users max, 100 items/month",
          "cta": "Start Free"
        },
        {
          "name": "Starter",
          "price_monthly": 29,
          "price_yearly": 279,
          "yearly_savings": "2 mois offerts",
          "target_segment": "Freelances, Solo",
          "features_included": ["f1", "f2", "f3"],
          "limitations": "5 users max",
          "margin": 0.82,
          "cta": "Start Trial"
        },
        {
          "name": "Professional",
          "price_monthly": 79,
          "price_yearly": 758,
          "yearly_savings": "2 mois offerts",
          "target_segment": "Small teams, PME",
          "features_included": ["f1", "f2", "f3", "f4", "f5"],
          "limitations": "20 users max",
          "margin": 0.89,
          "badge": "Most Popular",
          "cta": "Start Trial"
        },
        {
          "name": "Business",
          "price_monthly": 199,
          "price_yearly": 1910,
          "yearly_savings": "2 mois offerts",
          "target_segment": "Growing companies",
          "features_included": ["All features", "Priority support"],
          "limitations": "Unlimited users",
          "margin": 0.93,
          "cta": "Start Trial"
        },
        {
          "name": "Enterprise",
          "price_monthly": "Custom",
          "price_yearly": "Custom",
          "target_segment": "Large organizations",
          "features_included": ["Everything", "SLA", "Dedicated AM"],
          "limitations": "None",
          "margin": 0.95,
          "cta": "Contact Sales"
        }
      ],
      "price_ratio_analysis": {
        "starter_to_pro": 2.72,
        "pro_to_business": 2.52,
        "status": "Well balanced"
      }
    }
  }
}
```

### 3.25 Output utilisateur
```
✓ Agent 5 terminé
📋 Structure tarifaire optimisée : 5 plans
💰 Free → 29€ → 79€ → 199€ → Custom
🎯 Plan recommandé : Professional (79€) - Marge 89%
✅ Ratios Good-Better-Best : optimaux
🧠 Tactiques appliquées : Charm pricing + Anchoring

→ Prêt à lancer l'Agent 6
```

---

## AGENT 6 : A/B Testing & Validation Agent

### 3.26 Objectif
Définir une stratégie de test et validation du pricing avant le lancement complet.

### 3.27 Questions posées à l'utilisateur

1. **"Avez-vous déjà du trafic sur votre site/app ?"**
   - Type : Oui/Non
   - Si Oui : "Combien de visiteurs/mois ?"
   - Stockage : `testing.existing_traffic`

2. **"Combien de variantes de pricing souhaitez-vous tester ?"**
   - Type : Numérique (2-3 recommandé)
   - Stockage : `testing.number_of_variants`

3. **"Quelle est votre métrique de succès principale ?"**
   - Options :
     - Taux de conversion (signup → paid)
     - MRR total
     - Nombre de clients
     - Revenue per visitor
     - LTV moyen
   - Stockage : `testing.primary_metric`

4. **"Quel niveau de confiance statistique visez-vous ?"**
   - Options : 90%, 95% (recommandé), 99%
   - Stockage : `testing.confidence_level`

5. **"Combien de temps minimum êtes-vous prêt à tester ?"**
   - Type : Nombre de semaines (minimum 2)
   - Stockage : `testing.test_duration_weeks`

6. **"Voulez-vous tester différents éléments au-delà du prix ?"**
   - Options :
     - Copy de la page pricing
     - Nombre de plans affichés
     - Mise en avant du plan recommandé
     - Période d'essai gratuit (7j vs 14j vs 30j)
   - Type : Multi-choix
   - Stockage : `testing.additional_test_elements`

7. **"Avez-vous un segment spécifique à tester en priorité ?"**
   - Type : Choix parmi les segments définis (Agent 2)
   - Stockage : `testing.priority_segment`

### 3.28 Processus d'exécution

1. **Calcul de la taille d'échantillon nécessaire**
   ```python
   # Formule : n = (Z² × p × (1-p)) / E²
   # Z = score z pour niveau de confiance
   # p = taux de conversion baseline estimé
   # E = marge d'erreur acceptable (5%)
   
   Pour 95% confiance, détecter +20% amélioration :
   n ≈ 385 conversions par variante
   ```

2. **Estimation de la durée du test**
   ```python
   Durée = (n × nb_variantes) / (visiteurs_mensuels × taux_conversion)
   ```

3. **Création des variantes de test**
   - Variante A (Control) : Pricing actuel ou concurrent moyen
   - Variante B : Pricing optimisé (Agent 5)
   - Variante C (optionnel) : Pricing alternatif

4. **Simulation Monte Carlo**
   - Simule 10 000 scénarios de test
   - Variables aléatoires : taux de conversion, churn, distribution plans
   - Output : Distribution des résultats possibles
   - Probabilité de succès de chaque variante

5. **Plan de déploiement**
   - Phase 1 : Test 50/50 sur trafic limité (10%)
   - Phase 2 : Si gagnant clair → 80/20
   - Phase 3 : Déploiement complet du gagnant
   - Durée estimée par phase

6. **KPIs à tracker**
   - Taux de clic sur CTA
   - Taux de signup (trial)
   - Taux de conversion trial → paid
   - MRR par variante
   - Churn à J+30
   - Revenue per visitor (RPV)

### 3.29 Données stockées

```json
{
  "testing": {
    "existing_traffic": 5000,
    "baseline_conversion_rate": 0.02,
    "number_of_variants": 3,
    "primary_metric": "conversion_rate",
    "confidence_level": 0.95,
    "test_duration_weeks": 4,
    "sample_size_needed": {
      "per_variant": 385,
      "total": 1155,
      "weeks_to_reach": 4.2
    },
    "variants": [
      {
        "name": "Control - Market Average",
        "pricing": {
          "basic": 25,
          "pro": 75,
          "business": 200
        },
        "expected_conversion": 0.02,
        "expected_mrr": 3750
      },
      {
        "name": "Optimized - Value Based",
        "pricing": {
          "starter": 29,
          "professional": 79,
          "business": 199
        },
        "expected_conversion": 0.024,
        "expected_mrr": 4740
      },
      {
        "name": "Premium Positioning",
        "pricing": {
          "starter": 39,
          "professional": 99,
          "business": 249
        },
        "expected_conversion": 0.018,
        "expected_mrr": 4482
      }
    ],
    "monte_carlo_simulation": {
      "iterations": 10000,
      "results": {
        "control": {
          "avg_mrr": 3750,
          "std_dev": 450,
          "probability_best": 0.15
        },
        "optimized": {
          "avg_mrr": 4740,
          "std_dev": 520,
          "probability_best": 0.72
        },
        "premium": {
          "avg_mrr": 4482,
          "std_dev": 580,
          "probability_best": 0.13
        }
      },
      "recommended_variant": "Optimized - Value Based",
      "confidence": "72% chance d'être le meilleur"
    },
    "deployment_plan": {
      "phase_1": {
        "duration_weeks": 2,
        "traffic_split": "33/33/33 sur 10% du trafic",
        "goal": "Validation initiale"
      },
      "phase_2": {
        "duration_weeks": 2,
        "traffic_split": "80/20 (gagnant/control)",
        "goal": "Confirmation avec volume"
      },
      "phase_3": {
        "action": "Déploiement 100% variante gagnante",
        "monitoring": "30 jours"
      }
    },
    "kpis_to_track": [
      "Click-through rate sur CTA",
      "Trial signup rate",
      "Trial-to-paid conversion",
      "MRR par variante",
      "Churn rate J+30",
      "Average revenue per user (ARPU)",
      "Time to first value"
    ],
    "early_stopping_rules": {
      "if_variant_loses_by": "30%",
      "after_minimum": "100 conversions",
      "then": "Stop et rediriger trafic"
    }
  }
}
```

### 3.30 Output utilisateur
```
✓ Agent 6 terminé
🧪 3 variantes définies pour A/B test
📊 Échantillon nécessaire : 385 conversions/variante
⏱️ Durée estimée : 4 semaines
🎯 Variante recommandée : "Optimized" (72% prob. succès)
📈 Uplift estimé : +26% MRR vs control

Plan de test :
  Phase 1 (2 sem) : Test 33/33/33 sur 10% trafic
  Phase 2 (2 sem) : Confirmation 80/20
  Phase 3 : Déploiement 100%

→ Prêt à lancer l'Agent 7 (Présentation)
```

---

## AGENT 7 : Presentation & Dashboard Agent

### 3.31 Objectif
Synthétiser toutes les données collectées et générer une présentation exécutive claire et actionable.

### 3.32 Questions posées à l'utilisateur

1. **"Quel format de présentation préférez-vous ?"**
   - Options :
     - Dashboard HTML interactif (recommandé)
     - Rapport PDF
     - Présentation PowerPoint
     - Document Markdown
     - Tous les formats
   - Stockage : `presentation.output_format`

2. **"Qui est l'audience de cette présentation ?"**
   - Options :
     - Moi-même (fondateur solo)
     - Équipe interne
     - Investisseurs
     - Board/Conseil
   - Adapte le niveau de détail et le vocabulaire
   - Stockage : `presentation.audience`

3. **"Voulez-vous inclure les données brutes et méthodologie ?"**
   - Type : Oui/Non
   - Si Non : présentation synthétique uniquement
   - Stockage : `presentation.include_methodology`

4. **"Souhaitez-vous des recommandations d'actions immédiates ?"**
   - Type : Oui (défaut)
   - Génère une roadmap d'implémentation
   - Stockage : `presentation.include_action_plan`

### 3.33 Processus d'exécution

1. **Lecture du Document Central**
   - Parse `pricing_data.json`
   - Vérifie la complétude de chaque section
   - Identifie les insights clés

2. **Génération de la structure**
   ```
   1. Executive Summary (1 page)
   2. Market Analysis (données Agent 1)
   3. Target Segments & Value (Agent 2)
   4. Cost Structure (Agent 3)
   5. Financial Projections (Agent 4)
   6. Recommended Pricing (Agent 5)
   7. Testing Strategy (Agent 6)
   8. Action Plan & Next Steps
   9. Appendix (données brutes)
   ```

3. **Création des visualisations**
   - Graphique : Prix concurrents (bar chart)
   - Graphique : Structure de coûts (pie chart)
   - Graphique : Projections MRR (line chart)
   - Graphique : Comparaison scénarios (grouped bar)
   - Tableau : Pricing final par plan
   - Heatmap : Feature matrix par plan

4. **Génération des insights automatiques**
   - "Votre pricing est X% en dessous de la moyenne marché"
   - "Plan Professional génère 68% du revenu projeté"
   - "Break-even atteint au mois 7 avec ce pricing"
   - "Margin optimale : 89% sur plan Pro"

5. **Création de l'action plan**
   ```
   Semaine 1-2 : Implémentation du pricing
   Semaine 3-4 : Setup A/B test
   Semaine 5-8 : Collecte données test
   Semaine 9 : Analyse et décision
   Semaine 10+ : Déploiement gagnant
   ```

6. **Export multi-format**
   - HTML : Dashboard interactif avec filtres
   - PDF : Rapport statique pour partage
   - JSON : Données brutes pour intégration
   - CSV : Tableaux pour Excel

### 3.34 Structure du Dashboard HTML

```html
<!DOCTYPE html>
<html>
<head>
  <title>Pricing Strategy - [Product Name]</title>
  <!-- Tailwind CSS, Chart.js -->
</head>
<body>
  <!-- Navigation sidebar -->
  <nav>
    <a href="#summary">Executive Summary</a>
    <a href="#market">Market Analysis</a>
    <a href="#costs">Cost Analysis</a>
    <a href="#pricing">Recommended Pricing</a>
    <a href="#projections">Financial Projections</a>
    <a href="#testing">Testing Plan</a>
    <a href="#actions">Action Plan</a>
  </nav>

  <!-- Section 1: Executive Summary -->
  <section id="summary">
    <h1>Executive Summary</h1>
    <div class="key-metrics">
      <div class="metric-card">
        <h3>Recommended Pricing</h3>
        <p class="large">29€ - 79€ - 199€</p>
      </div>
      <div class="metric-card">
        <h3>Projected MRR (M12)</h3>
        <p class="large">15,450€</p>
      </div>
      <div class="metric-card">
        <h3>Break-even</h3>
        <p class="large">Month 7</p>
      </div>
      <div class="metric-card">
        <h3>Target Margin</h3>
        <p class="large">89%</p>
      </div>
    </div>
    
    <div class="insights">
      <h3>🎯 Key Insights</h3>
      <ul>
        <li>Your pricing is 12% below market average - opportunity for value capture</li>
        <li>Professional plan (79€) will drive 68% of revenue</li>
        <li>Cost structure allows for 89% gross margin - excellent SaaS economics</li>
        <li>A/B test shows 72% probability of 26% revenue uplift</li>
      </ul>
    </div>
  </section>

  <!-- Section 2: Market Analysis -->
  <section id="market">
    <h2>Competitive Market Analysis</h2>
    <canvas id="competitorPricingChart"></canvas>
    
    <div class="market-stats">
      <table>
        <tr>
          <th>Segment</th>
          <th>Your Price</th>
          <th>Market Avg</th>
          <th>Difference</th>
        </tr>
        <tr>
          <td>Entry</td>
          <td>29€</td>
          <td>25€</td>
          <td class="positive">+16%</td>
        </tr>
        <!-- ... -->
      </table>
    </div>
    
    <div class="strategy-breakdown">
      <h3>Competitive Strategies Identified</h3>
      <ul>
        <li>60% use per-user pricing</li>
        <li>70% offer 14-day free trial</li>
        <li>40% have freemium tier</li>
      </ul>
    </div>
  </section>

  <!-- Section 3: Cost Analysis -->
  <section id="costs">
    <h2>Cost Structure Analysis</h2>
    <canvas id="costBreakdownChart"></canvas>
    
    <div class="cost-details">
      <h3>Fixed Costs: 17,800€/month</h3>
      <h3>Variable Cost per User: 2.90€</h3>
      <h3>Minimum Viable Price (70% margin): 9.67€</h3>
    </div>
    
    <div class="breakeven-table">
      <h3>Break-even Analysis by Price Point</h3>
      <!-- Table -->
    </div>
  </section>

  <!-- Section 4: Recommended Pricing -->
  <section id="pricing">
    <h2>🎯 Recommended Pricing Structure</h2>
    
    <div class="pricing-table">
      <!-- Beautiful pricing cards -->
      <div class="plan-card">
        <h3>Starter</h3>
        <p class="price">29€<span>/month</span></p>
        <p class="yearly">279€/year (save 20%)</p>
        <ul class="features">
          <li>✓ Feature 1</li>
          <li>✓ Feature 2</li>
          <li>✓ Up to 5 users</li>
        </ul>
        <div class="metrics">
          <p>Margin: 82%</p>
          <p>Target: Freelances</p>
        </div>
      </div>
      
      <div class="plan-card featured">
        <span class="badge">Most Popular</span>
        <h3>Professional</h3>
        <p class="price">79€<span>/month</span></p>
        <p class="yearly">758€/year (save 20%)</p>
        <ul class="features">
          <li>✓ All Starter features</li>
          <li>✓ Feature 3</li>
          <li>✓ Feature 4</li>
          <li>✓ Up to 20 users</li>
        </ul>
        <div class="metrics">
          <p>Margin: 89%</p>
          <p>Target: Small Teams</p>
          <p class="highlight">68% projected revenue</p>
        </div>
      </div>
      
      <!-- Business & Enterprise cards -->
    </div>
    
    <div class="rationale">
      <h3>📊 Why This Structure Works</h3>
      <ul>
        <li><strong>Price anchoring:</strong> Business plan makes Pro appear reasonable</li>
        <li><strong>Good-Better-Best ratio:</strong> 1x - 2.7x - 6.9x (optimal)</li>
        <li><strong>Margin optimization:</strong> All plans exceed 80% gross margin</li>
        <li><strong>Market positioning:</strong> Competitive with premium perception</li>
      </ul>
    </div>
  </section>

  <!-- Section 5: Financial Projections -->
  <section id="projections">
    <h2>📈 12-Month Financial Projections</h2>
    <canvas id="mrrProjectionChart"></canvas>
    
    <div class="scenario-comparison">
      <h3>Scenario Comparison</h3>
      <canvas id="scenarioComparisonChart"></canvas>
    </div>
    
    <div class="projection-table">
      <!-- Monthly breakdown table -->
    </div>
    
    <div class="key-milestones">
      <h3>🎯 Key Milestones</h3>
      <ul>
        <li><strong>Month 3:</strong> 100 customers, 6,800€ MRR</li>
        <li><strong>Month 7:</strong> Break-even reached (250 customers)</li>
        <li><strong>Month 12:</strong> 550 customers, 15,450€ MRR</li>
      </ul>
    </div>
  </section>

  <!-- Section 6: Testing Strategy -->
  <section id="testing">
    <h2>🧪 A/B Testing Strategy</h2>
    
    <div class="test-overview">
      <h3>Test Configuration</h3>
      <ul>
        <li>Duration: 4 weeks</li>
        <li>Sample size: 385 conversions/variant</li>
        <li>Confidence level: 95%</li>
        <li>Primary metric: Conversion rate</li>
      </ul>
    </div>
    
    <div class="variants">
      <!-- Variant comparison -->
    </div>
    
    <div class="simulation-results">
      <h3>Monte Carlo Simulation (10,000 iterations)</h3>
      <canvas id="simulationChart"></canvas>
      <p class="recommendation">
        <strong>Recommendation:</strong> Variant "Optimized" has 72% probability 
        of being the best performer with projected +26% MRR uplift.
      </p>
    </div>
  </section>

  <!-- Section 7: Action Plan -->
  <section id="actions">
    <h2>🚀 Implementation Action Plan</h2>
    
    <div class="timeline">
      <div class="phase">
        <h3>Phase 1: Preparation (Week 1-2)</h3>
        <ul class="checklist">
          <li>☐ Update pricing page with new structure</li>
          <li>☐ Configure Stripe products & prices</li>
          <li>☐ Update onboarding flow</li>
          <li>☐ Prepare marketing copy</li>
          <li>☐ Setup analytics tracking</li>
        </ul>
      </div>
      
      <div class="phase">
        <h3>Phase 2: A/B Test Setup (Week 3-4)</h3>
        <ul class="checklist">
          <li>☐ Implement split testing tool (VWO/Optimizely)</li>
          <li>☐ Create variant pages</li>
          <li>☐ Setup conversion tracking</li>
          <li>☐ Soft launch to 10% traffic</li>
        </ul>
      </div>
      
      <div class="phase">
        <h3>Phase 3: Testing (Week 5-8)</h3>
        <ul class="checklist">
          <li>☐ Monitor daily metrics</li>
          <li>☐ Collect customer feedback</li>
          <li>☐ Adjust if early stopping triggered</li>
        </ul>
      </div>
      
      <div class="phase">
        <h3>Phase 4: Analysis & Deploy (Week 9-10)</h3>
        <ul class="checklist">
          <li>☐ Statistical significance analysis</li>
          <li>☐ Choose winning variant</li>
          <li>☐ Full deployment (100% traffic)</li>
          <li>☐ Monitor for 30 days</li>
        </ul>
      </div>
    </div>
    
    <div class="resources-needed">
      <h3>Resources Required</h3>
      <ul>
        <li>Developer time: ~20 hours</li>
        <li>Designer time: ~8 hours (pricing page redesign)</li>
        <li>Marketing: Copy updates</li>
        <li>Tools: A/B testing platform (~99€/month)</li>
      </ul>
    </div>
    
    <div class="risks">
      <h3>⚠️ Risks & Mitigation</h3>
      <table>
        <tr>
          <th>Risk</th>
          <th>Probability</th>
          <th>Mitigation</th>
        </tr>
        <tr>
          <td>Lower conversion than expected</td>
          <td>Medium</td>
          <td>Grandfather existing users, offer migration incentives</td>
        </tr>
        <tr>
          <td>Negative customer feedback on price increase</td>
          <td>Low</td>
          <td>Strong value communication, testimonials</td>
        </tr>
        <tr>
          <td>Insufficient test traffic</td>
          <td>Low</td>
          <td>Extend test duration or use Bayesian statistics</td>
        </tr>
      </table>
    </div>
  </section>

  <!-- Section 8: Appendix -->
  <section id="appendix">
    <h2>📎 Appendix</h2>
    
    <details>
      <summary>Raw Data: Competitive Analysis</summary>
      <!-- JSON data prettified -->
    </details>
    
    <details>
      <summary>Detailed Cost Breakdown</summary>
      <!-- Tables -->
    </details>
    
    <details>
      <summary>Financial Model Assumptions</summary>
      <!-- List of all assumptions -->
    </details>
    
    <details>
      <summary>Methodology & Sources</summary>
      <!-- How data was collected -->
    </details>
  </section>

  <!-- Footer with export options -->
  <footer>
    <button onclick="exportPDF()">📄 Export as PDF</button>
    <button onclick="exportJSON()">💾 Export Data (JSON)</button>
    <button onclick="exportCSV()">📊 Export Tables (CSV)</button>
  </footer>

  <script src="charts.js"></script>
</body>
</html>
```

### 3.35 Données stockées

```json
{
  "presentation": {
    "generated_at": "2025-10-10T14:30:00Z",
    "output_format": ["html", "pdf"],
    "audience": "internal_team",
    "include_methodology": true,
    "include_action_plan": true,
    "executive_summary": {
      "recommended_pricing": {
        "starter": 29,
        "professional": 79,
        "business": 199,
        "enterprise": "custom"
      },
      "key_metrics": {
        "projected_mrr_month_12": 15450,
        "breakeven_month": 7,
        "target_gross_margin": 0.89,
        "cac_ltv_ratio": 8.2
      },
      "top_insights": [
        "Pricing 12% below market average - room for value capture",
        "Professional plan drives 68% of projected revenue",
        "89% gross margin achievable across all plans",
        "72% probability of 26% revenue uplift with optimized pricing"
      ]
    },
    "visualizations_generated": [
      "competitor_pricing_comparison.png",
      "cost_structure_breakdown.png",
      "mrr_projection_12_months.png",
      "scenario_comparison.png",
      "monte_carlo_simulation.png",
      "feature_matrix_heatmap.png"
    ],
    "action_plan": {
      "total_duration_weeks": 10,
      "phases": 4,
      "immediate_actions": [
        "Update Stripe product configuration",
        "Redesign pricing page",
        "Setup A/B testing infrastructure"
      ],
      "success_criteria": [
        "Achieve statistical significance in A/B test",
        "Maintain conversion rate above 2%",
        "Reach break-even by month 8"
      ]
    }
  }
}
```

### 3.36 Output utilisateur
```
✓ Agent 7 terminé

📊 PRÉSENTATION GÉNÉRÉE

Formats créés :
  ✓ Dashboard HTML interactif : pricing_dashboard.html
  ✓ Rapport PDF : pricing_strategy_report.pdf
  ✓ Données brutes : pricing_data.json
  ✓ Export CSV : pricing_tables.csv

📈 Résumé Exécutif :
  
  PRICING RECOMMANDÉ
  ├─ Starter : 29€/mois (Margin: 82%)
  ├─ Professional : 79€/mois (Margin: 89%) ⭐ Most Popular
  ├─ Business : 199€/mois (Margin: 93%)
  └─ Enterprise : Custom

  PROJECTIONS (12 mois)
  ├─ MRR mois 12 : 15,450€
  ├─ Break-even : Mois 7
  ├─ Clients : 550
  └─ CAC/LTV : 1:8.2

  A/B TEST
  ├─ Durée : 4 semaines
  ├─ Variante recommandée : "Optimized"
  └─ Uplift estimé : +26% MRR

🚀 PROCHAINES ÉTAPES (voir dashboard pour détails)
  Week 1-2 : Implémentation
  Week 3-4 : Setup A/B test
  Week 5-8 : Collecte données
  Week 9-10 : Déploiement

→ Ouvrez pricing_dashboard.html dans votre navigateur
```

---

## 4. Spécifications Techniques

### 4.1 Architecture des agents CLI

```bash
# Structure du projet
pricing-agents/
├── agents/
│   ├── agent_1_competitive.py
│   ├── agent_2_targeting.py
│   ├── agent_3_costs.py
│   ├── agent_4_modeling.py
│   ├── agent_5_optimization.py
│   ├── agent_6_testing.py
│   └── agent_7_presentation.py
├── shared/
│   ├── data_store.py          # Gestion du pricing_data.json
│   ├── validators.py          # Validation des inputs
│   ├── scrapers.py            # Scrapers réutilisables
│   ├── calculators.py         # Fonctions de calcul
│   └── visualizations.py      # Génération de graphiques
├── templates/
│   ├── dashboard.html
│   ├── report.md
│   └── charts_config.json
├── main.py                    # Point d'entrée principal
├── pricing_data.json          # Document central
├── requirements.txt
└── README.md
```

### 4.2 Interface CLI

```bash
# Lancer l'assistant complet
$ python main.py start

# Lancer un agent spécifique
$ python main.py run-agent 1
$ python main.py run-agent 2
# etc.

# Reprendre là où on s'est arrêté
$ python main.py resume

# Regénérer seulement la présentation
$ python main.py generate-presentation

# Export des données
$ python main.py export --format pdf
$ python main.py export --format html
```

### 4.3 Exemple d'implémentation (Agent 1)

```python
# agents/agent_1_competitive.py

import click
from playwright.sync_api import sync_playwright
from shared.data_store import DataStore
from shared.validators import validate_url

class CompetitiveAgent:
    def __init__(self):
        self.store = DataStore()
        self.data = {
            "competitors": [],
            "market_analysis": {}
        }
    
    def run(self):
        click.echo("🤖 Agent 1: Competitive Intelligence")
        click.echo("=" * 50)
        
        # Question 1
        product_name = click.prompt("Quel est le nom de votre produit SaaS ?")
        self.store.set("project_info.product_name", product_name)
        
        # Question 2
        product_desc = click.prompt("Décrivez en une phrase ce que fait votre produit")
        self.store.set("project_info.product_description", product_desc)
        
        # Question 3
        category = click.prompt("Quelle est votre catégorie de SaaS ?")
        self.store.set("project_info.category", category)
        
        # Question 4
        competitors_str = click.prompt(
            "Listez 5 à 10 concurrents (séparés par des virgules)"
        )
        competitors = [c.strip() for c in competitors_str.split(",")]
        
        if len(competitors) < 3:
            click.echo("⚠️  Minimum 3 concurrents requis", err=True)
            return False
        
        # Question 5
        has_indirect = click.confirm("Voulez-vous inclure des concurrents indirects ?")
        
        indirect_competitors = []
        if has_indirect:
            indirect_str = click.prompt("Listez 3-5 concurrents indirects")
            indirect_competitors = [c.strip() for c in indirect_str.split(",")]
        
        # Question 6
        custom_urls = click.prompt(
            "URLs spécifiques de pages pricing ? (optionnel, Enter pour skip)",
            default="",
            show_default=False
        )
        
        # Scraping
        click.echo("\n🔍 Scraping en cours...")
        with click.progressbar(competitors, label="Analyse des concurrents") as bar:
            for competitor in bar:
                competitor_data = self.scrape_competitor(competitor)
                if competitor_data:
                    self.data["competitors"].append(competitor_data)
        
        # Analyse
        click.echo("\n📊 Analyse du marché...")
        self.data["market_analysis"] = self.analyze_market()
        
        # Sauvegarde
        self.store.set("competitive_analysis", self.data)
        self.store.mark_agent_complete(1)
        
        # Output
        self.display_summary()
        
        return True
    
    def scrape_competitor(self, competitor_name):
        """Scrape pricing info from competitor"""
        # Implementation avec Playwright
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()
                
                # Recherche page pricing
                search_url = f"https://www.google.com/search?q={competitor_name}+pricing"
                page.goto(search_url)
                
                # Extract first result, visit, scrape
                # ... implementation détaillée ...
                
                browser.close()
                
                return {
                    "name": competitor_name,
                    "url": "...",
                    "plans": [...],
                    "pricing_model": "per_user"
                }
        except Exception as e:
            click.echo(f"❌ Erreur pour {competitor_name}: {str(e)}", err=True)
            return None
    
    def analyze_market(self):
        """Analyze collected competitor data"""
        if not self.data["competitors"]:
            return {}
        
        prices = {
            "basic": [],
            "pro": [],
            "enterprise": []
        }
        
        for comp in self.data["competitors"]:
            for plan in comp.get("plans", []):
                tier = self._categorize_plan(plan["name"])
                prices[tier].append(plan["price_monthly"])
        
        return {
            "average_price_basic": sum(prices["basic"]) / len(prices["basic"]) if prices["basic"] else 0,
            "average_price_pro": sum(prices["pro"]) / len(prices["pro"]) if prices["pro"] else 0,
            "average_price_enterprise": sum(prices["enterprise"]) / len(prices["enterprise"]) if prices["enterprise"] else 0,
            "freemium_percentage": self._calc_freemium_percent(),
            "common_features": self._extract_common_features()
        }
    
    def _categorize_plan(self, plan_name):
        """Categorize plan into basic/pro/enterprise"""
        plan_lower = plan_name.lower()
        if any(word in plan_lower for word in ["basic", "starter", "free", "solo"]):
            return "basic"
        elif any(word in plan_lower for word in ["enterprise", "business", "unlimited"]):
            return "enterprise"
        else:
            return "pro"
    
    def display_summary(self):
        """Display summary to user"""
        analysis = self.data["market_analysis"]
        
        click.echo("\n" + "="*50)
        click.echo("✓ Agent 1 terminé")
        click.echo("="*50)
        click.echo(f"📊 {len(self.data['competitors'])} concurrents analysés")
        click.echo(f"💰 Prix moyen détecté : {analysis.get('average_price_pro', 0):.0f}€/mois (plan Pro)")
        click.echo(f"📈 {analysis.get('pricing_model_distribution', {}).get('per_user', 0)}% utilisent un pricing per-user")
        click.echo(f"🎁 {analysis.get('freemium_percentage', 0)}% offrent un essai gratuit")
        click.echo("\n→ Données sauvegardées dans pricing_data.json")
        click.echo("→ Prêt à lancer l'Agent 2")

# Point d'entrée
if __name__ == "__main__":
    agent = CompetitiveAgent()
    agent.run()
```

### 4.4 Data Store (Gestion du Document Central)

```python
# shared/data_store.py

import json
from pathlib import Path
from datetime import datetime
from typing import Any, Dict

class DataStore:
    """Manage the central pricing_data.json file"""
    
    def __init__(self, file_path: str = "pricing_data.json"):
        self.file_path = Path(file_path)
        self.data = self._load()
    
    def _load(self) -> Dict:
        """Load existing data or create new structure"""
        if self.file_path.exists():
            with open(self.file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            return self._init_structure()
    
    def _init_structure(self) -> Dict:
        """Initialize empty data structure"""
        return {
            "project_info": {},
            "competitive_analysis": {},
            "cost_analysis": {},
            "financial_modeling": {},
            "segmentation": {},
            "optimization": {},
            "testing": {},
            "presentation": {},
            "metadata": {
                "created_at": datetime.now().isoformat(),
                "updated_at": datetime.now().isoformat(),
                "agents_completed": []
            }
        }
    
    def save(self):
        """Save data to file"""
        self.data["metadata"]["updated_at"] = datetime.now().isoformat()
        with open(self.file_path, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, indent=2, ensure_ascii=False)
    
    def get(self, path: str, default: Any = None) -> Any:
        """Get value by dot notation path"""
        keys = path.split('.')
        value = self.data
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return default
        return value
    
    def set(self, path: str, value: Any):
        """Set value by dot notation path"""
        keys = path.split('.')
        data = self.data
        for key in keys[:-1]:
            if key not in data:
                data[key] = {}
            data = data[key]
        data[keys[-1]] = value
        self.save()
    
    def mark_agent_complete(self, agent_number: int):
        """Mark an agent as completed"""
        completed = self.data["metadata"].get("agents_completed", [])
        if agent_number not in completed:
            completed.append(agent_number)
            self.data["metadata"]["agents_completed"] = sorted(completed)
            self.save()
    
    def get_completed_agents(self) -> list:
        """Get list of completed agent numbers"""
        return self.data["metadata"].get("agents_completed", [])
    
    def is_agent_complete(self, agent_number: int) -> bool:
        """Check if agent is completed"""
        return agent_number in self.get_completed_agents()
    
    def export_json(self, output_path: str):
        """Export data to JSON file"""
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, indent=2, ensure_ascii=False)
    
    def export_csv(self, output_path: str):
        """Export tables to CSV"""
        import csv
        # Implementation for exporting specific tables
        pass
```

### 4.5 Main Entry Point

```python
# main.py

import click
from agents.agent_1_competitive import CompetitiveAgent
from agents.agent_2_targeting import TargetingAgent
from agents.agent_3_costs import CostAnalysisAgent
from agents.agent_4_modeling import FinancialModelingAgent
from agents.agent_5_optimization import OptimizationAgent
from agents.agent_6_testing import TestingAgent
from agents.agent_7_presentation import PresentationAgent
from shared.data_store import DataStore

AGENTS = {
    1: CompetitiveAgent,
    2: TargetingAgent,
    3: CostAnalysisAgent,
    4: FinancialModelingAgent,
    5: OptimizationAgent,
    6: TestingAgent,
    7: PresentationAgent
}

@click.group()
def cli():
    """🚀 Pricing Strategy AI Agents - Find your optimal SaaS pricing"""
    pass

@cli.command()
def start():
    """Start the full pricing analysis workflow"""
    store = DataStore()
    
    click.echo("╔════════════════════════════════════════════╗")
    click.echo("║  🚀 Pricing Strategy AI Assistant        ║")
    click.echo("║  Find your optimal SaaS pricing           ║")
    click.echo("╚════════════════════════════════════════════╝")
    click.echo()
    
    completed = store.get_completed_agents()
    
    if completed:
        click.echo(f"✓ Agents déjà complétés: {', '.join(map(str, completed))}")
        if not click.confirm("Voulez-vous continuer là où vous vous êtes arrêté ?"):
            if click.confirm("Voulez-vous recommencer depuis le début ?"):
                store.data = store._init_structure()
                store.save()
                completed = []
            else:
                return
    
    # Run agents sequentially
    for agent_num in range(1, 8):
        if agent_num in completed:
            click.echo(f"\n⏭️  Agent {agent_num} déjà complété, passage au suivant...")
            continue
        
        click.echo(f"\n{'='*50}")
        click.echo(f"Starting Agent {agent_num}/7")
        click.echo(f"{'='*50}\n")
        
        agent_class = AGENTS[agent_num]
        agent = agent_class()
        
        try:
            success = agent.run()
            if not success:
                click.echo(f"\n❌ Agent {agent_num} a échoué")
                if not click.confirm("Voulez-vous réessayer ?"):
                    return
                agent.run()
            
            # Pause between agents
            if agent_num < 7:
                click.echo("\n" + "="*50)
                input("Appuyez sur Entrée pour lancer l'agent suivant...")
        
        except KeyboardInterrupt:
            click.echo("\n\n⏸️  Processus interrompu. Vos données sont sauvegardées.")
            click.echo("Lancez 'python main.py resume' pour continuer.")
            return
    
    click.echo("\n" + "="*50)
    click.echo("🎉 ANALYSE TERMINÉE !")
    click.echo("="*50)
    click.echo("\n📊 Votre stratégie de pricing complète est disponible dans:")
    click.echo("   - pricing_dashboard.html (ouvrir dans navigateur)")
    click.echo("   - pricing_strategy_report.pdf")
    click.echo("   - pricing_data.json (données brutes)")

@cli.command()
@click.argument('agent_number', type=click.IntRange(1, 7))
def run_agent(agent_number):
    """Run a specific agent by number (1-7)"""
    store = DataStore()
    
    # Check dependencies
    if agent_number > 1:
        required_agents = list(range(1, agent_number))
        completed = store.get_completed_agents()
        missing = [a for a in required_agents if a not in completed]
        
        if missing:
            click.echo(f"⚠️  Agents prérequis manquants: {', '.join(map(str, missing))}")
            if not click.confirm("Voulez-vous les exécuter maintenant ?"):
                return
            
            for agent_num in missing:
                agent_class = AGENTS[agent_num]
                agent = agent_class()
                agent.run()
    
    # Run requested agent
    agent_class = AGENTS[agent_number]
    agent = agent_class()
    agent.run()

@cli.command()
def resume():
    """Resume from where you left off"""
    store = DataStore()
    completed = store.get_completed_agents()
    
    if not completed:
        click.echo("Aucun agent complété. Lancez 'python main.py start'")
        return
    
    next_agent = max(completed) + 1
    
    if next_agent > 7:
        click.echo("✓ Tous les agents sont déjà complétés!")
        if click.confirm("Voulez-vous régénérer la présentation ?"):
            agent = PresentationAgent()
            agent.run()
        return
    
    click.echo(f"Reprise à l'Agent {next_agent}/7...")
    
    for agent_num in range(next_agent, 8):
        agent_class = AGENTS[agent_num]
        agent = agent_class()
        agent.run()
        
        if agent_num < 7:
            input("\nAppuyez sur Entrée pour continuer...")

@cli.command()
def status():
    """Show current progress"""
    store = DataStore()
    completed = store.get_completed_agents()
    
    click.echo("\n📊 STATUT DU PROJET")
    click.echo("="*50)
    
    for i in range(1, 8):
        status = "✓" if i in completed else "○"
        agent_name = AGENTS[i].__name__.replace("Agent", "")
        click.echo(f"{status} Agent {i}: {agent_name}")
    
    click.echo("\n" + "="*50)
    click.echo(f"Progression: {len(completed)}/7 agents complétés")
    
    if len(completed) < 7:
        click.echo(f"\nProchain agent: {len(completed) + 1}")
        click.echo("Lancez 'python main.py resume' pour continuer")

@cli.command()
@click.option('--format', type=click.Choice(['html', 'pdf', 'json', 'csv', 'all']), default='all')
def export(format):
    """Export results in specified format"""
    store = DataStore()
    
    if not store.is_agent_complete(7):
        click.echo("⚠️  L'Agent 7 (Présentation) doit être complété avant l'export")
        return
    
    formats_to_export = [format] if format != 'all' else ['html', 'pdf', 'json', 'csv']
    
    for fmt in formats_to_export:
        click.echo(f"Exportation {fmt.upper()}...")
        if fmt == 'html':
            agent = PresentationAgent()
            agent.generate_html_dashboard()
        elif fmt == 'pdf':
            agent = PresentationAgent()
            agent.generate_pdf_report()
        elif fmt == 'json':
            store.export_json('pricing_data_export.json')
        elif fmt == 'csv':
            store.export_csv('pricing_tables.csv')
        
        click.echo(f"✓ {fmt.upper()} exporté")

@cli.command()
def reset():
    """Reset all data and start fresh"""
    if click.confirm("⚠️  Cela va supprimer toutes les données. Continuer ?", abort=True):
        store = DataStore()
        store.data = store._init_structure()
        store.save()
        click.echo("✓ Données réinitialisées")

if __name__ == '__main__':
    cli()
```

---

## 5. Dépendances et Installation

### 5.1 requirements.txt

```txt
# Core
click==8.1.7
python-dotenv==1.0.0

# Web Scraping
playwright==1.40.0
beautifulsoup4==4.12.2
lxml==4.9.3
requests==2.31.0

# Data Processing
pandas==2.1.4
numpy==1.26.2
scipy==1.11.4

# API Integration
anthropic==0.7.8
openai==1.6.1  # Si besoin pour d'autres LLM

# Visualization
plotly==5.18.0
matplotlib==3.8.2
seaborn==0.13.0

# PDF Generation
reportlab==4.0.7
weasyprint==60.1

# Storage
SQLAlchemy==2.0.23

# Utilities
python-dateutil==2.8.2
pytz==2023.3
```

### 5.2 Installation

```bash
# Cloner le repo
git clone https://github.com/your-repo/pricing-agents.git
cd pricing-agents

# Créer environnement virtuel
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate  # Windows

# Installer dépendances
pip install -r requirements.txt

# Installer Playwright browsers
playwright install

# Configuration
cp .env.example .env
# Éditer .env avec vos clés API

# Premier lancement
python main.py start
```

### 5.3 Configuration (.env)

```bash
# API Keys
ANTHROPIC_API_KEY=your_anthropic_key_here
SERP_API_KEY=your_serp_api_key  # Pour recherche Google

# Scraping
SCRAPING_DELAY_SECONDS=2
MAX_RETRIES=3
HEADLESS_BROWSER=true

# Financial
DEFAULT_CURRENCY=EUR
DEFAULT_EXCHANGE_RATE_USD_EUR=0.92

# Testing
DEFAULT_CONFIDENCE_LEVEL=0.95
MIN_TEST_DURATION_WEEKS=2

# Output
OUTPUT_DIR=./output
ENABLE_SCREENSHOTS=true
```

---

## 6. Flow d'exécution détaillé

### 6.1 Séquence complète

```
USER → lance "python main.py start"
  ↓
SYSTEM → Vérifie pricing_data.json
  ↓ (si existe)
SYSTEM → Affiche agents complétés, propose resume ou restart
  ↓
AGENT 1 → Pose 6 questions
  ↓
USER → Répond
  ↓
AGENT 1 → Scrape + Analyse + Sauvegarde dans pricing_data.json
  ↓
AGENT 1 → Affiche résumé + "Appuyez sur Entrée pour Agent 2"
  ↓
USER → Appuie sur Entrée
  ↓
AGENT 2 → Pose 8 questions sur cible/valeur
  ↓
USER → Répond
  ↓
AGENT 2 → Calculs + Sauvegarde + Résumé
  ↓
[...même pattern pour Agents 3, 4, 5, 6...]
  ↓
AGENT 7 → Pose 4 questions sur présentation
  ↓
AGENT 7 → Lit TOUT le pricing_data.json
  ↓
AGENT 7 → Génère dashboard HTML + PDF + exports
  ↓
SYSTEM → Affiche "🎉 Terminé! Ouvrez pricing_dashboard.html"
```

### 6.2 Gestion des erreurs

```python
# Dans chaque agent
try:
    # Exécution normale
    result = self.scrape_competitor(url)
except Exception as e:
    # Log l'erreur
    logger.error(f"Erreur: {e}")
    
    # Propose à l'utilisateur
    if click.confirm("Erreur détectée. Réessayer ?"):
        # Retry
        result = self.scrape_competitor(url)
    else:
        # Continue avec données partielles
        click.echo("⚠️  Continuation avec données partielles")
        result = None

# Validation des données critiques
if not self.validate_required_data():
    click.echo("❌ Données insuffisantes pour continuer")
    return False
```

### 6.3 Système de checkpoints

```python
# Après chaque agent
def checkpoint(agent_number):
    store = DataStore()
    store.mark_agent_complete(agent_number)
    
    # Backup
    backup_path = f"backups/pricing_data_agent_{agent_number}.json"
    store.export_json(backup_path)
    
    click.echo(f"✓ Checkpoint Agent {agent_number} sauvegardé")
```

---

## 7. Exemples de prompts Claude Code

### 7.1 Pour Agent 1 (Scraping)

```
Tu es Agent 1 du système de pricing. Ta mission : créer un script Python avec Click qui :

1. Pose ces 6 questions à l'utilisateur :
   - Nom du produit SaaS
   - Description en une phrase
   - Catégorie (CRM, PM, etc.)
   - Liste de 5-10 concurrents
   - Concurrents indirects (optionnel)
   - URLs pricing personnalisées (optionnel)

2. Utilise Playwright pour scraper les pages pricing de chaque concurrent
   - Cherche les URLs avec Google si non fournies
   - Extrait : nom des plans, prix mensuel/annuel, features, limites
   - Gère les erreurs (404, captcha, etc.)
   - Prend screenshots pour référence

3. Normalise les données :
   - Convertit tout en EUR/mois
   - Catégorise les plans (Basic/Pro/Enterprise)
   - Identifie le modèle de pricing (per-user, flat, usage-based)

4. Calcule des statistiques :
   - Prix moyen par segment
   - Distribution des stratégies
   - Features communes
   - % avec freemium/trial

5. Sauvegarde TOUT dans pricing_data.json via DataStore class :
   ```json
   {
     "competitive_analysis": {
       "competitors": [...],
       "market_analysis": {...}
     }
   }
   ```

6. Affiche un résumé formaté à l'utilisateur

Utilise la classe DataStore fournie pour la persistence.
Le code doit être robuste, avec gestion d'erreurs et validations.
```

### 7.2 Pour Agent 7 (Présentation)

```
Tu es Agent 7, le générateur de présentation finale. Ta mission :

1. Lis le fichier pricing_data.json complet (toutes les données des 6 agents précédents)

2. Pose 4 questions rapides :
   - Format souhaité (HTML/PDF/Markdown/Tous)
   - Audience (solo/équipe/investisseurs/board)
   - Inclure méthodologie détaillée ?
   - Inclure action plan ?

3. Génère un dashboard HTML interactif avec :
   - Navigation sidebar vers sections
   - Executive summary avec KPIs clés en cards
   - Graphiques pour chaque analyse :
     * Comparaison pricing concurrents (bar chart)
     * Structure de coûts (pie chart)
     * Projections MRR 12 mois (line chart)
     * Comparaison scénarios (grouped bars)
     * Feature matrix (heatmap)
   - Pricing table stylée avec badges "Most Popular"
   - Timeline du plan d'action
   - Sections expand/collapse pour détails
   - Export buttons (PDF/JSON/CSV)

4. Utilise Plotly.js pour les graphiques interactifs

5. Génère aussi :
   - PDF statique du rapport (via WeasyPrint)
   - Export JSON des données brutes
   - Export CSV des tableaux

6. Affiche résumé final à l'utilisateur avec chemins des fichiers générés

Template HTML fourni dans templates/dashboard.html
Utilise Tailwind CSS via CDN pour le styling.
```

---

## 8. Livrables finaux

### 8.1 Fichiers générés

```
output/
├── pricing_dashboard.html          # Dashboard interactif principal
├── pricing_strategy_report.pdf     # Rapport PDF (15-20 pages)
├── pricing_data.json               # Données brutes complètes
├── pricing_tables.csv              # Tableaux exportables
├── screenshots/                    # Screenshots des concurrents
│   ├── competitor_1_pricing.png
│   ├── competitor_2_pricing.png
│   └── ...
└── charts/                         # Graphiques exportés
    ├── competitor_comparison.png
    ├── cost_breakdown.png
    ├── mrr_projections.png
    └── scenario_comparison.png
```

### 8.2 Contenu du dashboard HTML

**Sections :**
1. Executive Summary (vue d'ensemble 30 secondes)
2. Market Intelligence (Agent 1)
3. Target Segments & Value (Agent 2)
4. Cost Analysis (Agent 3)
5. Financial Projections (Agent 4)
6. Recommended Pricing (Agent 5) ⭐ Section principale
7. Testing Strategy (Agent 6)
8. Action Plan (roadmap 10 semaines)
9. Appendix (données brutes, méthodologie)

**Interactivité :**
- Filtres par segment de clientèle
- Toggle entre vue mensuelle/annuelle
- Comparaison scénarios en temps réel
- Calculateurs interactifs (ROI, break-even)
- Export sections individuelles

---

## 9. Critères de succès

### 9.1 Pour chaque agent

- ✅ Pose toutes les questions prévues
- ✅ Valide les inputs utilisateur
- ✅ Exécute les calculs/scraping sans erreur
- ✅ Sauvegarde correctement dans pricing_data.json
- ✅ Affiche un résumé clair et actionable
- ✅ Marque l'agent comme complété

### 9.2 Pour le système complet

- ✅ Workflow séquentiel fluide
- ✅ Persistance des données entre sessions
- ✅ Capacité à reprendre après interruption
- ✅ Gestion robuste des erreurs
- ✅ Dashboard professionnel et exploitable
- ✅ Recommandations data-driven et justifiées
- ✅ Temps total < 45 minutes pour l'utilisateur

### 9.3 Qualité des recommandations

- ✅ Pricing aligné avec la valeur délivrée
- ✅ Marges respectant les standards SaaS (70%+)
- ✅ Structure de plans cohérente (Good-Better-Best)
- ✅ Compétitif par rapport au marché
- ✅ Projections financières réalistes
- ✅ Plan de test statistiquement valide

---

## 10. Roadmap d'implémentation

### Phase 1 : MVP (Semaine 1-2)
- [ ] Setup projet et structure
- [ ] Implémenter DataStore
- [ ] Créer Agent 1 (Competitive)
- [ ] Créer Agent 5 (Optimization simplifié)
- [ ] Créer Agent 7 (Dashboard basique)
- [ ] Test end-to-end du MVP

### Phase 2 : Agents complets (Semaine 3-4)
- [ ] Implémenter Agent 2 (Targeting)
- [ ] Implémenter Agent 3 (Costs)
- [ ] Implémenter Agent 4 (Modeling)
- [ ] Améliorer scraping avec retry logic
- [ ] Ajouter validations complètes

### Phase 3 : Testing & Présentation (Semaine 5)
- [ ] Implémenter Agent 6 (Testing)
- [ ] Dashboard HTML complet avec Plotly
- [ ] Génération PDF
- [ ] Exports multiples
- [ ] Tests utilisateurs

### Phase 4 : Polish & Deploy (Semaine 6)
- [ ] Améliorer UX du CLI
- [ ] Gestion erreurs robuste
- [ ] Documentation complète
- [ ] Déploiement (PyPI package)
- [ ] Vidéo YouTube

---

## 11. Notes techniques importantes

### 11.1 Scraping considerations

```python
# Rate limiting
import time
time.sleep(random.uniform(2, 5))  # Entre chaque requête

# Rotation user agents
USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64)...',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)...',
]

# Retry avec backoff exponentiel
from tenacity import retry, wait_exponential, stop_after_attempt

@retry(wait=wait_exponential(min=4, max=60), stop=stop_after_attempt(3))
def scrape_with_retry(url):
    # Scraping code
    pass
```

### 11.2 Performance

```python
# Scraping parallèle (attention au rate limiting)
from concurrent.futures import ThreadPoolExecutor

with ThreadPoolExecutor(max_workers=3) as executor:
    results = executor.map(scrape_competitor, competitors)

# Cache des recherches
import functools
from cachetools import cached, TTLCache

@cached(cache=TTLCache(maxsize=100, ttl=3600))
def search_pricing_page(competitor_name):
    # Search logic
    pass
```

### 11.3 Data validation

```python
from pydantic import BaseModel, validator, Field

class CompetitorPlan(BaseModel):
    name: str
    price_monthly: float = Field(gt=0)
    price_yearly: Optional[float] = None
    features: List[str]
    
    @validator('price_yearly')
    def yearly_must_be_less_than_12x_monthly(cls, v, values):
        if v and 'price_monthly' in values:
            if v >= values['price_monthly'] * 12:
                raise ValueError('Yearly price should offer discount')
        return v
```

---

## 12. FAQ Technique

**Q: Comment gérer les concurrents sans page pricing publique ?**
R: L'agent demande à l'utilisateur de fournir une estimation manuelle, ou skip ce concurrent avec un warning.

**Q: Et si l'utilisateur interrompt en plein milieu d'un agent ?**
R: Chaque question sauvegarde immédiatement. L'agent peut reprendre là où il s'est arrêté, ou redemander les réponses incomplètes.

**Q: Comment gérer différentes devises ?**
R: Tout est converti en EUR via API de taux de change (fixer.io ou exchangerate-api.com).

**Q: Le scraping est bloqué par captcha ?**
R: Utilise stealth mode de Playwright. Si échec, demande URL alternative ou skip.

**Q: L'utilisateur ne connaît pas ses coûts exacts ?**
R: Agent 3 fournit des valeurs par défaut basées sur des benchmarks SaaS, et continue avec des estimations.

**Q: Comment assurer la qualité des recommandations de l'IA ?**
R: Validation par règles métier (marges min, ratios plans, cohérence) avant présentation finale.

---

## 13. Conclusion

Ce PRD définit un système complet de 7 agents séquentiels pour aider les fondateurs SaaS à déterminer leur pricing optimal. Chaque agent :

✅ Pose des questions ciblées
✅ Collecte/calcule des données spécifiques
✅ Alimente un document central JSON
✅ Fournit un résumé immédiat
✅ Permet de passer à l'agent suivant

Le dernier agent (7) synthétise TOUT dans un dashboard professionnel et actionable.

**Prochaines étapes :**
1. Valider ce PRD avec l'équipe
2. Commencer implémentation par Agent 1 + DataStore + Agent 7 MVP
3. Tester avec 3-5 beta users
4. Itérer basé sur feedback
5. Enregistrer la vidéo YouTube avec le système en action

**Temps estimé de développement complet : 6 semaines**
**Temps utilisateur pour analyse complète : 30-45 minutes**