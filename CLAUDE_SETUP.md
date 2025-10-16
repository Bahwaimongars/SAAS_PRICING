# 🤖 Configuration de Claude AI pour les Insights Intelligents

Ce guide vous explique comment activer l'intégration Claude pour obtenir des insights AI de haute qualité dans vos analyses de pricing.

## 📋 Prérequis

- Un compte Anthropic (gratuit pour commencer)
- Une clé API Anthropic
- Budget estimé : ~$0.10-0.50 par analyse complète

## 🚀 Installation en 3 étapes

### Étape 1 : Créer votre compte Anthropic

1. Allez sur [console.anthropic.com](https://console.anthropic.com/)
2. Créez un compte ou connectez-vous
3. Ajoutez un moyen de paiement (5$ de crédit gratuit offert)

### Étape 2 : Obtenir votre clé API

1. Dans la console Anthropic, allez dans **Settings > API Keys**
2. Cliquez sur **Create Key**
3. Donnez un nom à votre clé (ex: "pricing-analysis")
4. **Copiez la clé** (vous ne pourrez la voir qu'une fois !)

### Étape 3 : Configurer votre projet

```bash
# 1. Copiez le fichier d'exemple
cp .env.example .env

# 2. Éditez le fichier .env
# Remplacez "your_anthropic_api_key_here" par votre vraie clé
ANTHROPIC_API_KEY=sk-ant-api03-xxxxxxxxxxxx
```

**✅ C'est tout !** Le système détectera automatiquement votre clé API.

## 🎯 Fonctionnalités activées

Avec Claude API activé, vous obtenez :

### 1. **Résumé Exécutif Intelligent** ✨
Un paragraphe concis et percutant qui :
- Pose le problème initial
- Présente la recommandation clé
- Justifie avec des chiffres
- Donne la prochaine action prioritaire

**Exemple :**
> "Votre produit VidGen est positionné dans un marché à forte variabilité de prix (24€ à 270€). Nous recommandons une stratégie à 3 paliers (49€, 119€, 299€) qui maximise la capture de valeur tout en restant 15% sous la moyenne premium. Avec 89% de marge sur le plan Professional, vous atteignez le break-even à 23 clients. Action immédiate : implémenter et tester la variante à 119€."

### 2. **Insights Contextualisés** 🧠
5-7 insights clés qui analysent :
- ✅ Positionnement prix vs marché (trop cher/pas assez)
- ✅ Cohérence coûts/marges/prix
- ✅ Opportunités de monétisation cachées
- ✅ Risques identifiés avec solutions
- ✅ Recommandations stratégiques prioritaires

**Exemple d'insight :**
> **Attention : Structure de coûts élevée**
> Votre coût variable de 70€/user est 3x supérieur à la moyenne du marché (20-25€). Cela limite vos options de pricing compétitif. Recommandation : négociez un pricing par paliers avec Google VEO3 ou automatisez davantage le support client pour réduire les 50€/user de temps humain.

## 💰 Tarification Anthropic

| Modèle | Input | Output | Coût/analyse |
|--------|-------|--------|--------------|
| Claude Sonnet 4 | $3/1M tokens | $15/1M tokens | ~$0.10-0.50 |
| Claude Haiku | $0.25/1M tokens | $1.25/1M tokens | ~$0.02-0.10 |

**Pour une analyse complète :**
- Input : ~2000-3000 tokens (vos données)
- Output : ~1500-2500 tokens (insights générés)
- **Coût total : ~$0.10-0.30** par run

**Crédit gratuit :** Anthropic offre généralement 5$ de crédit → **~20-50 analyses gratuites** !

## 🔧 Sans Claude API

Si vous ne configurez pas la clé API, **le système fonctionne quand même** avec :
- ✅ Tous les calculs (marges, break-even, projections)
- ✅ Scraping automatique des concurrents
- ✅ Insights basés sur des règles prédéfinies
- ❌ Pas de résumé exécutif personnalisé
- ❌ Insights moins contextualisés

**Exemple d'insight sans IA :**
> "✓ Votre pricing est 40% en dessous de la moyenne marché"

**Avec IA :**
> "Votre plan Professional à 79€ est 40% sous la moyenne marché (130€), ce qui vous positionne en stratégie de pénétration. C'est cohérent avec vos coûts variables élevés (70€), mais limite votre marge à 11%. Considérez un repositionnement à 119€ (+50%) pour atteindre une marge de 40% tout en restant compétitif face à Canva (90€) et HeyGen (110€)."

## 🧪 Tester votre configuration

```bash
# Lancez l'Agent 7 pour voir si Claude est activé
python agents/agent_7_presentation.py

# Vous devriez voir :
# ✓ Claude API activée pour insights intelligents
```

Si vous voyez une erreur :
```
⚠️  Claude API non disponible: ANTHROPIC_API_KEY not found
```

→ Vérifiez que votre fichier `.env` existe et contient la bonne clé.

## 🛡️ Sécurité

**IMPORTANT :**
- ✅ Le fichier `.env` est déjà dans `.gitignore`
- ❌ Ne commitez JAMAIS votre clé API dans Git
- ❌ Ne partagez JAMAIS votre clé API publiquement
- ✅ Utilisez des clés séparées pour dev/prod
- ✅ Régénérez votre clé si elle est exposée

## ❓ FAQ

### Puis-je utiliser un autre modèle Claude ?

Oui ! Éditez `shared/claude_integration.py` ligne 17 :
```python
self.model = "claude-haiku-4-20250514"  # Moins cher
# ou
self.model = "claude-opus-4-20250514"   # Plus puissant
```

### Combien de crédits vais-je consommer ?

Chaque run complet consomme :
- Agent 7 : ~2500 tokens (~$0.08)
- Total : **~8-10 centimes par analyse**

Avec 5$ de crédit gratuit → **~50-60 analyses**

### Claude ne fonctionne pas, pourquoi ?

Vérifiez :
1. ✅ Fichier `.env` existe et contient votre clé
2. ✅ La clé commence par `sk-ant-api03-`
3. ✅ Vous avez des crédits sur votre compte Anthropic
4. ✅ `pip install anthropic` est bien installé

### Puis-je utiliser GPT-4 à la place ?

Pas actuellement, mais vous pouvez facilement adapter le code :
1. Copiez `shared/claude_integration.py` → `shared/openai_integration.py`
2. Remplacez `anthropic` par `openai`
3. Modifiez `agent_7_presentation.py` pour importer votre nouveau module

## 📚 Ressources

- [Documentation API Anthropic](https://docs.anthropic.com/claude/reference/)
- [Console Anthropic](https://console.anthropic.com/)
- [Tarification Claude](https://www.anthropic.com/pricing)
- [Exemples de prompts](https://docs.anthropic.com/claude/docs/prompt-library)

---

**Besoin d'aide ?** Ouvrez une issue sur GitHub ou consultez la documentation complète.
