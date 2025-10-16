# shared/claude_integration.py

import os
from typing import Dict, List, Optional
from anthropic import Anthropic
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class ClaudeAnalyzer:
    """Integration with Claude API for intelligent insights"""

    def __init__(self):
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError(
                "ANTHROPIC_API_KEY not found in environment variables. "
                "Please set it in your .env file."
            )
        self.client = Anthropic(api_key=api_key)
        self.model = "claude-sonnet-4-20250514"

    def generate_insights(self, pricing_data: Dict) -> Dict[str, any]:
        """Generate intelligent insights from pricing data"""

        # Prepare the prompt with all collected data
        prompt = self._build_insights_prompt(pricing_data)

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=2000,
                temperature=0.7,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )

            # Extract the text response
            insights_text = response.content[0].text

            # Parse the response into structured insights
            insights = self._parse_insights_response(insights_text)

            return insights

        except Exception as e:
            print(f"Error calling Claude API: {str(e)}")
            return self._generate_fallback_insights(pricing_data)

    def _build_insights_prompt(self, pricing_data: Dict) -> str:
        """Build the prompt for Claude with all pricing data"""

        product_name = pricing_data.get("project_info", {}).get("product_name", "Product")
        competitive_analysis = pricing_data.get("competitive_analysis", {})
        cost_analysis = pricing_data.get("cost_analysis", {})
        segmentation = pricing_data.get("segmentation", {})
        optimization = pricing_data.get("optimization", {})
        financial_modeling = pricing_data.get("financial_modeling", {})

        prompt = f"""Tu es un expert en stratégie de pricing SaaS. Analyse les données suivantes et génère des insights actionnables et percutants.

PRODUIT: {product_name}

ANALYSE CONCURRENTIELLE:
- Concurrents analysés: {len(competitive_analysis.get('competitors', []))}
- Prix moyen marché (Pro): {competitive_analysis.get('market_analysis', {}).get('average_price_pro', 'N/A')}€
- Prix minimum: {competitive_analysis.get('market_analysis', {}).get('min_price', 'N/A')}€
- Prix maximum: {competitive_analysis.get('market_analysis', {}).get('max_price', 'N/A')}€

STRUCTURE DE COÛTS:
- Coûts fixes mensuels: {cost_analysis.get('fixed_costs_monthly', {}).get('total', 'N/A')}€
- Coût variable par user: {cost_analysis.get('variable_costs_per_user', {}).get('total', 'N/A')}€
- Prix minimum pour 70% marge: {cost_analysis.get('margin_targets', {}).get('minimum_price_for_70_margin', 'N/A')}€

PRICING RECOMMANDÉ:
{self._format_pricing_plans(optimization.get('final_pricing_structure', {}).get('plans', []))}

PROJECTIONS FINANCIÈRES:
- Scénario recommandé: {financial_modeling.get('recommended_scenario', 'N/A')}
- MRR projeté (mois 12): {self._get_year_1_mrr(financial_modeling)}€

Génère 5-7 insights clés au format suivant:

INSIGHT 1: [Titre court et percutant]
[Explication détaillée en 2-3 phrases avec les données chiffrées]

INSIGHT 2: [Titre court et percutant]
[Explication détaillée en 2-3 phrases avec les données chiffrées]

...

Focus sur:
1. Positionnement prix vs marché (trop cher/pas assez cher)
2. Cohérence coûts/marges/prix
3. Opportunités de monétisation
4. Risques identifiés
5. Recommandations stratégiques prioritaires

Sois direct, chiffré, et actionnable. Utilise des pourcentages et comparaisons concrètes.
"""
        return prompt

    def _format_pricing_plans(self, plans: List[Dict]) -> str:
        """Format pricing plans for the prompt"""
        if not plans:
            return "Aucun plan défini"

        result = []
        for plan in plans:
            name = plan.get('name', 'Unknown')
            price = plan.get('price_monthly', 0)
            margin = plan.get('margin', 0) * 100
            result.append(f"  - {name}: {price}€/mois (marge: {margin:.0f}%)")

        return "\n".join(result)

    def _get_year_1_mrr(self, financial_modeling: Dict) -> str:
        """Extract year 1 MRR from financial modeling"""
        scenarios = financial_modeling.get('scenarios', [])
        if not scenarios:
            return "N/A"

        recommended_name = financial_modeling.get('recommended_scenario')
        for scenario in scenarios:
            if scenario.get('name') == recommended_name:
                return f"{scenario.get('year_1_mrr', 0):,.2f}"

        # Fallback to first scenario
        return f"{scenarios[0].get('year_1_mrr', 0):,.2f}"

    def _parse_insights_response(self, response_text: str) -> Dict[str, List[str]]:
        """Parse Claude's response into structured insights"""
        insights = []

        # Split by "INSIGHT" markers
        parts = response_text.split("INSIGHT")[1:]  # Skip first empty part

        for part in parts:
            # Extract title and content
            lines = part.strip().split('\n', 1)
            if len(lines) >= 2:
                title = lines[0].strip().lstrip('1234567890:. ')
                content = lines[1].strip()
                insights.append({
                    "title": title,
                    "content": content
                })

        return {
            "insights": insights,
            "raw_response": response_text
        }

    def _generate_fallback_insights(self, pricing_data: Dict) -> Dict[str, List]:
        """Generate basic insights without AI if API fails"""
        insights = []

        # Competitive positioning
        market_avg = pricing_data.get('competitive_analysis', {}).get('market_analysis', {}).get('average_price_pro', 0)
        your_plans = pricing_data.get('optimization', {}).get('final_pricing_structure', {}).get('plans', [])

        if market_avg > 0 and your_plans:
            your_pro_price = next((p['price_monthly'] for p in your_plans if 'Professional' in p.get('name', '')), 0)
            if your_pro_price > 0:
                diff_pct = ((your_pro_price - market_avg) / market_avg) * 100
                insights.append({
                    "title": "Positionnement prix vs marché",
                    "content": f"Votre plan Professional à {your_pro_price}€ est {abs(diff_pct):.0f}% {'au-dessus' if diff_pct > 0 else 'en-dessous'} de la moyenne du marché ({market_avg:.0f}€)."
                })

        # Margin analysis
        cost_var = pricing_data.get('cost_analysis', {}).get('variable_costs_per_user', {}).get('total', 0)
        if cost_var > 0 and your_plans:
            for plan in your_plans[:3]:
                price = plan.get('price_monthly', 0)
                if price > 0:
                    margin = ((price - cost_var) / price) * 100
                    status = "excellente" if margin >= 70 else "correcte" if margin >= 50 else "faible"
                    insights.append({
                        "title": f"Marge {plan.get('name')}: {status}",
                        "content": f"Avec un coût variable de {cost_var:.2f}€, votre plan {plan.get('name')} à {price}€ génère une marge de {margin:.0f}%."
                    })

        if not insights:
            insights.append({
                "title": "Analyse en cours",
                "content": "Les insights détaillés seront générés une fois toutes les données collectées."
            })

        return {
            "insights": insights,
            "raw_response": "Fallback insights (API non disponible)"
        }

    def generate_executive_summary(self, pricing_data: Dict) -> str:
        """Generate executive summary for the presentation"""

        prompt = f"""Tu es un expert en stratégie SaaS. Rédige un résumé exécutif concis (4-5 phrases maximum) pour cette stratégie de pricing.

CONTEXTE:
{self._build_summary_context(pricing_data)}

Rédige un résumé qui:
1. Pose le problème initial
2. Présente la recommandation clé (prix)
3. Justifie avec 1-2 chiffres clés
4. Donne la prochaine action prioritaire

Ton: professionnel, confiant, orienté action.
Format: texte brut, pas de bullet points.
"""

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=300,
                temperature=0.6,
                messages=[{"role": "user", "content": prompt}]
            )

            return response.content[0].text.strip()

        except Exception as e:
            print(f"Error generating summary: {str(e)}")
            return self._fallback_summary(pricing_data)

    def _build_summary_context(self, pricing_data: Dict) -> str:
        """Build context for executive summary"""
        product = pricing_data.get('project_info', {}).get('product_name', 'Product')
        plans = pricing_data.get('optimization', {}).get('final_pricing_structure', {}).get('plans', [])

        context = f"Produit: {product}\n"
        context += f"Plans tarifaires: {len(plans)}\n"

        if plans:
            prices = [p.get('price_monthly', 0) for p in plans if p.get('price_monthly', 0) > 0]
            if prices:
                context += f"Fourchette: {min(prices)}€ - {max(prices)}€\n"

        return context

    def _fallback_summary(self, pricing_data: Dict) -> str:
        """Fallback summary if API fails"""
        product = pricing_data.get('project_info', {}).get('product_name', 'votre produit')
        plans = pricing_data.get('optimization', {}).get('final_pricing_structure', {}).get('plans', [])

        if not plans:
            return f"Analyse de pricing complétée pour {product}. Consultez les détails ci-dessous pour la stratégie recommandée."

        prices = [p.get('price_monthly', 0) for p in plans if p.get('price_monthly', 0) > 0]

        return (
            f"Nous recommandons une stratégie à {len(plans)} plans pour {product}, "
            f"allant de {min(prices)}€ à {max(prices)}€ par mois. "
            f"Cette structure maximise la capture de valeur tout en restant compétitive. "
            f"Prochaine étape : implémenter et lancer les tests A/B."
        )
