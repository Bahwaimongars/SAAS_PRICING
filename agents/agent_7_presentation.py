# agents/agent_7_presentation.py

import click
import json
from pathlib import Path
from datetime import datetime
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from shared.data_store import DataStore
from shared.visualizations import generate_pricing_table_html, generate_metric_card_html, format_currency

# Try to import Claude integration
try:
    from shared.claude_integration import ClaudeAnalyzer
    CLAUDE_AVAILABLE = True
except (ImportError, ValueError) as e:
    CLAUDE_AVAILABLE = False
    print(f"⚠️  Claude API non disponible: {str(e)}")


class PresentationAgent:
    """Agent 7: Presentation & Dashboard Generator"""

    def __init__(self):
        self.store = DataStore()
        self.output_dir = Path("output")
        self.output_dir.mkdir(exist_ok=True)

        # Initialize Claude analyzer if available
        self.claude = None
        if CLAUDE_AVAILABLE:
            try:
                self.claude = ClaudeAnalyzer()
                click.echo("✓ Claude API activée pour insights intelligents")
            except Exception as e:
                click.echo(f"⚠️  Claude API non disponible: {str(e)}")
                self.claude = None

    def run(self) -> bool:
        """Main execution flow"""
        click.echo("🤖 Agent 7: Presentation & Dashboard Generator")
        click.echo("="*50)
        click.echo("Génération de votre présentation finale.\n")

        try:
            # Question 1: Output format
            click.echo("1️⃣  Quel format de présentation préférez-vous ?")
            click.echo("   1. Dashboard HTML interactif (recommandé)")
            click.echo("   2. Rapport Markdown")
            click.echo("   3. Les deux")

            format_choice = click.prompt("   ", type=int, default=1)

            # Question 2: Audience
            click.echo("\n2️⃣  Qui est l'audience de cette présentation ?")
            click.echo("   1. Moi-même (fondateur solo)")
            click.echo("   2. Équipe interne")
            click.echo("   3. Investisseurs")

            audience_choice = click.prompt("   ", type=int, default=1)
            audiences = ["solo", "internal_team", "investors"]
            audience = audiences[audience_choice - 1]

            # Question 3: Include methodology
            include_methodology = click.confirm(
                "\n3️⃣  Inclure les données brutes et méthodologie ?",
                default=True
            )

            # Question 4: Action plan
            include_action_plan = click.confirm(
                "\n4️⃣  Inclure les recommandations d'actions immédiates ?",
                default=True
            )

            click.echo("\n📊 Génération de la présentation...")

            # Generate HTML dashboard
            if format_choice in [1, 3]:
                self.generate_html_dashboard(audience, include_methodology, include_action_plan)
                click.echo("   ✓ Dashboard HTML créé")

            # Generate Markdown report
            if format_choice in [2, 3]:
                self.generate_markdown_report(include_methodology, include_action_plan)
                click.echo("   ✓ Rapport Markdown créé")

            # Export data
            self.store.export_json(str(self.output_dir / "pricing_data.json"))
            self.store.export_csv(str(self.output_dir / "pricing_tables.csv"))

            # Save presentation metadata
            self.store.set("presentation", {
                "generated_at": datetime.now().isoformat(),
                "output_format": ["html", "markdown"][format_choice - 1] if format_choice < 3 else "both",
                "audience": audience,
                "include_methodology": include_methodology,
                "include_action_plan": include_action_plan
            })

            self.store.mark_agent_complete(7)

            self._display_summary()

            return True

        except Exception as e:
            click.echo(f"\n❌ Erreur: {str(e)}", err=True)
            return False

    def generate_html_dashboard(self, audience="solo", include_methodology=True, include_action_plan=True):
        """Generate interactive HTML dashboard"""
        # Get all data
        product_name = self.store.get("project_info.product_name", "Votre Produit")
        pricing_plans = self.store.get("optimization.final_pricing_structure.plans", [])
        market_analysis = self.store.get("competitive_analysis.market_analysis", {})
        financial_model = self.store.get("financial_modeling", {})
        testing = self.store.get("testing", {})

        # Create HTML content
        html_content = f"""<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Pricing Strategy - {product_name}</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
    <style>
        body {{ font-family: 'Inter', sans-serif; }}
        .metric-card {{ @apply bg-white p-6 rounded-lg shadow-lg border-l-4 border-blue-500; }}
        .pricing-card {{ @apply bg-white p-8 rounded-xl shadow-lg hover:shadow-2xl transition-shadow; }}
        .pricing-card.featured {{ @apply ring-2 ring-blue-500; }}
        .badge {{ @apply bg-blue-500 text-white px-3 py-1 rounded-full text-sm font-semibold; }}
    </style>
</head>
<body class="bg-gray-50">
    <div class="min-h-screen">
        <!-- Header -->
        <header class="bg-gradient-to-r from-blue-600 to-purple-600 text-white py-8">
            <div class="container mx-auto px-4">
                <h1 class="text-4xl font-bold">Stratégie de Pricing - {product_name}</h1>
                <p class="text-blue-100 mt-2">Analyse complète et recommandations</p>
            </div>
        </header>

        <!-- Executive Summary -->
        <section class="container mx-auto px-4 py-12">
            <h2 class="text-3xl font-bold mb-8">📊 Executive Summary</h2>

            {self._generate_executive_summary_section()}

            <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-12">
                {self._generate_metric_cards(pricing_plans, financial_model)}
            </div>

            <div class="bg-white p-8 rounded-lg shadow-lg">
                <h3 class="text-2xl font-semibold mb-4">🎯 Key Insights</h3>
                <ul class="space-y-3 text-gray-700">
                    {self._generate_insights(market_analysis, pricing_plans)}
                </ul>
            </div>
        </section>

        <!-- Pricing Structure -->
        <section class="bg-gray-100 py-12">
            <div class="container mx-auto px-4">
                <h2 class="text-3xl font-bold mb-8">💰 Structure Tarifaire Recommandée</h2>

                <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-{len(pricing_plans)} gap-6">
                    {self._generate_pricing_cards(pricing_plans)}
                </div>
            </div>
        </section>

        <!-- Market Analysis -->
        <section class="container mx-auto px-4 py-12">
            <h2 class="text-3xl font-bold mb-8">📈 Analyse de Marché</h2>
            <div class="bg-white p-8 rounded-lg shadow-lg">
                {self._generate_market_analysis_section(market_analysis)}
            </div>
        </section>

        <!-- Financial Projections -->
        <section class="bg-gray-100 py-12">
            <div class="container mx-auto px-4">
                <h2 class="text-3xl font-bold mb-8">📊 Projections Financières</h2>
                <div class="bg-white p-8 rounded-lg shadow-lg">
                    {self._generate_financial_projections(financial_model)}
                </div>
            </div>
        </section>

        <!-- Testing Strategy -->
        <section class="container mx-auto px-4 py-12">
            <h2 class="text-3xl font-bold mb-8">🧪 Stratégie de Test</h2>
            <div class="bg-white p-8 rounded-lg shadow-lg">
                {self._generate_testing_section(testing)}
            </div>
        </section>

        {self._generate_action_plan() if include_action_plan else ""}

        <!-- Footer -->
        <footer class="bg-gray-800 text-white py-8 mt-12">
            <div class="container mx-auto px-4 text-center">
                <p>Généré le {datetime.now().strftime("%d/%m/%Y à %H:%M")}</p>
                <p class="text-gray-400 text-sm mt-2">Pricing Strategy AI Agents v1.0</p>
            </div>
        </footer>
    </div>
</body>
</html>"""

        # Write to file
        output_file = self.output_dir / "pricing_dashboard.html"
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(html_content)

        return str(output_file)

    def _generate_executive_summary_section(self):
        """Generate executive summary text - powered by Claude AI"""
        if self.claude:
            try:
                pricing_data = self.store.data
                summary_text = self.claude.generate_executive_summary(pricing_data)

                return f"""
                <div class="bg-gradient-to-r from-blue-50 to-purple-50 p-6 rounded-lg mb-8 border-l-4 border-blue-500">
                    <p class="text-lg text-gray-800 leading-relaxed">
                        {summary_text}
                    </p>
                    <div class="mt-3 text-sm text-gray-600 flex items-center">
                        <span class="inline-block mr-2">✨</span>
                        <span>Résumé généré par IA avec Claude</span>
                    </div>
                </div>
                """
            except Exception as e:
                click.echo(f"⚠️  Erreur lors de la génération du résumé: {str(e)}")

        # No summary section if Claude is not available
        return ""

    def _generate_metric_cards(self, plans, financial):
        """Generate metric summary cards"""
        cards = []

        # Recommended pricing
        if plans:
            popular = [p for p in plans if p.get("badge") == "Most Popular"]
            if popular:
                price = popular[0].get("price_monthly", 0)
                cards.append(f"""
                <div class="metric-card">
                    <div class="text-gray-500 text-sm font-semibold uppercase">Prix Recommandé</div>
                    <div class="text-3xl font-bold text-gray-900 mt-2">{price}€/mois</div>
                    <div class="text-green-600 text-sm mt-2">Plan le plus populaire</div>
                </div>
                """)

        # MRR Projection
        scenarios = financial.get("scenarios", [])
        if scenarios:
            recommended = [s for s in scenarios if s["name"] == financial.get("recommended_scenario")]
            if recommended and recommended[0].get("projections"):
                last_month = recommended[0]["projections"][-1]
                mrr = last_month.get("mrr", 0)
                cards.append(f"""
                <div class="metric-card">
                    <div class="text-gray-500 text-sm font-semibold uppercase">MRR Projeté (M12)</div>
                    <div class="text-3xl font-bold text-gray-900 mt-2">{mrr:,.0f}€</div>
                    <div class="text-blue-600 text-sm mt-2">{last_month.get('customers', 0)} clients</div>
                </div>
                """)

        # Margin
        if plans:
            popular = [p for p in plans if p.get("badge") == "Most Popular"]
            if popular:
                margin = popular[0].get("margin", 0)
                cards.append(f"""
                <div class="metric-card">
                    <div class="text-gray-500 text-sm font-semibold uppercase">Marge Cible</div>
                    <div class="text-3xl font-bold text-gray-900 mt-2">{int(margin * 100)}%</div>
                    <div class="text-green-600 text-sm mt-2">Excellent pour SaaS</div>
                </div>
                """)

        # CAC/LTV
        if scenarios and recommended and recommended[0].get("projections"):
            ratio = recommended[0]["projections"][-1].get("cac_ltv_ratio", 0)
            cards.append(f"""
            <div class="metric-card">
                <div class="text-gray-500 text-sm font-semibold uppercase">CAC/LTV Ratio</div>
                <div class="text-3xl font-bold text-gray-900 mt-2">1:{ratio:.1f}</div>
                <div class="text-green-600 text-sm mt-2">Très bon ratio</div>
            </div>
            """)

        return "".join(cards)

    def _generate_insights(self, market, plans):
        """Generate key insights list - powered by Claude AI when available"""

        # Try to use Claude for intelligent insights
        if self.claude:
            try:
                pricing_data = self.store.data
                claude_insights = self.claude.generate_insights(pricing_data)

                insights_html = []
                for insight in claude_insights.get("insights", []):
                    title = insight.get("title", "")
                    content = insight.get("content", "")
                    insights_html.append(f"""
                    <li class="mb-4">
                        <div class="font-semibold text-blue-700">✨ {title}</div>
                        <div class="text-gray-700 mt-1">{content}</div>
                    </li>
                    """)

                if insights_html:
                    return "".join(insights_html)
            except Exception as e:
                click.echo(f"⚠️  Erreur lors de la génération des insights Claude: {str(e)}")

        # Fallback to rule-based insights if Claude is not available
        insights = []

        # Market positioning
        if market:
            avg_pro = market.get("average_price_pro", 0)
            if plans and avg_pro > 0:
                user_price = [p.get("price_monthly", 0) for p in plans if p.get("badge") == "Most Popular"]
                if user_price:
                    diff_pct = ((user_price[0] - avg_pro) / avg_pro) * 100
                    if abs(diff_pct) > 5:
                        direction = "au-dessus" if diff_pct > 0 else "en dessous"
                        insights.append(f"<li>✓ Votre pricing est {abs(diff_pct):.0f}% {direction} de la moyenne marché</li>")

        # Revenue driver
        if plans:
            insights.append("<li>✓ Le plan Professional sera probablement votre principal générateur de revenus</li>")

        # Margins
        if plans:
            popular = [p for p in plans if p.get("badge") == "Most Popular"]
            if popular:
                margin = popular[0].get("margin", 0)
                if margin > 0.8:
                    insights.append(f"<li>✓ Excellente marge de {int(margin*100)}% - économies SaaS saines</li>")

        return "".join(insights) or "<li>Analyse en cours...</li>"

    def _generate_pricing_cards(self, plans):
        """Generate pricing cards HTML"""
        cards = []

        for plan in plans:
            is_popular = plan.get("badge") == "Most Popular"
            card_class = "border-2 border-blue-500" if is_popular else ""

            price = plan.get("price_monthly", 0)
            price_display = f"{price}€" if price > 0 else "Gratuit"

            features_html = "".join([f"<li class='flex items-center'><span class='text-green-500 mr-2'>✓</span>{f}</li>"
                                    for f in plan.get("features_included", [])[:5]])

            cards.append(f"""
            <div class="pricing-card {card_class} relative">
                {f'<span class="badge absolute top-4 right-4">Most Popular</span>' if is_popular else ''}
                <h3 class="text-2xl font-bold text-gray-900">{plan.get('name', '')}</h3>
                <div class="mt-4">
                    <span class="text-4xl font-bold">{price_display}</span>
                    {f'<span class="text-gray-500">/mois</span>' if price > 0 else ''}
                </div>
                <p class="text-gray-600 mt-2">{plan.get('target_segment', '')}</p>
                <ul class="mt-6 space-y-3">
                    {features_html}
                </ul>
                <button class="w-full mt-8 bg-blue-600 text-white py-3 rounded-lg font-semibold hover:bg-blue-700">
                    {plan.get('cta', 'Commencer')}
                </button>
            </div>
            """)

        return "".join(cards)

    def _generate_market_analysis_section(self, market):
        """Generate market analysis HTML"""
        if not market:
            return "<p>Pas de données d'analyse de marché disponibles.</p>"

        avg_basic = market.get("average_price_basic", 0)
        avg_pro = market.get("average_price_pro", 0)
        avg_ent = market.get("average_price_enterprise", 0)

        return f"""
        <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div class="text-center p-6 bg-blue-50 rounded-lg">
                <div class="text-sm text-gray-600">Prix Moyen Basic</div>
                <div class="text-3xl font-bold text-blue-600 mt-2">{avg_basic:.0f}€</div>
            </div>
            <div class="text-center p-6 bg-purple-50 rounded-lg">
                <div class="text-sm text-gray-600">Prix Moyen Pro</div>
                <div class="text-3xl font-bold text-purple-600 mt-2">{avg_pro:.0f}€</div>
            </div>
            <div class="text-center p-6 bg-green-50 rounded-lg">
                <div class="text-sm text-gray-600">Prix Moyen Enterprise</div>
                <div class="text-3xl font-bold text-green-600 mt-2">{avg_ent:.0f}€</div>
            </div>
        </div>
        """

    def _generate_financial_projections(self, financial):
        """Generate financial projections HTML"""
        scenarios = financial.get("scenarios", [])
        if not scenarios:
            return "<p>Pas de projections disponibles.</p>"

        recommended_name = financial.get("recommended_scenario", "")
        recommended = [s for s in scenarios if s["name"] == recommended_name]

        if not recommended:
            return "<p>Scénario recommandé non trouvé.</p>"

        scenario = recommended[0]
        projections = scenario.get("projections", [])

        if not projections:
            return "<p>Pas de données de projection.</p>"

        # Show month 1, 6, and 12
        milestones = [0, 5, 11] if len(projections) >= 12 else [0, len(projections)//2, -1]
        rows = []

        for i in milestones:
            if i < len(projections):
                p = projections[i]
                rows.append(f"""
                <tr class="border-b">
                    <td class="py-4 px-6 font-semibold">Mois {p['month']}</td>
                    <td class="py-4 px-6">{p['customers']}</td>
                    <td class="py-4 px-6 font-bold">{p['mrr']:,.0f}€</td>
                    <td class="py-4 px-6">{p['arr']:,.0f}€</td>
                </tr>
                """)

        return f"""
        <h3 class="text-xl font-semibold mb-4">Scénario: {scenario['name']}</h3>
        <table class="w-full">
            <thead class="bg-gray-50">
                <tr>
                    <th class="py-3 px-6 text-left">Période</th>
                    <th class="py-3 px-6 text-left">Clients</th>
                    <th class="py-3 px-6 text-left">MRR</th>
                    <th class="py-3 px-6 text-left">ARR</th>
                </tr>
            </thead>
            <tbody>
                {"".join(rows)}
            </tbody>
        </table>
        """

    def _generate_testing_section(self, testing):
        """Generate testing strategy HTML"""
        if not testing:
            return "<p>Pas de stratégie de test disponible.</p>"

        variants = testing.get("variants", [])
        sample_size = testing.get("sample_size_needed", {})

        variants_html = "".join([f"""
        <div class="border rounded-lg p-4">
            <h4 class="font-semibold">{v.get('name', '')}</h4>
            <p class="text-sm text-gray-600 mt-2">Conversion estimée: {v.get('expected_conversion', 0)*100:.1f}%</p>
        </div>
        """ for v in variants[:3]])

        return f"""
        <div class="space-y-6">
            <div>
                <h3 class="text-xl font-semibold mb-3">Configuration du Test</h3>
                <ul class="space-y-2 text-gray-700">
                    <li>• Durée: {testing.get('test_duration_weeks', 4)} semaines</li>
                    <li>• Échantillon: {sample_size.get('per_variant', 0)} conversions/variante</li>
                    <li>• Niveau de confiance: {int(testing.get('confidence_level', 0.95)*100)}%</li>
                </ul>
            </div>

            <div>
                <h3 class="text-xl font-semibold mb-3">Variantes</h3>
                <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
                    {variants_html}
                </div>
            </div>
        </div>
        """

    def _generate_action_plan(self):
        """Generate action plan section"""
        return """
        <section class="container mx-auto px-4 py-12">
            <h2 class="text-3xl font-bold mb-8">🚀 Plan d'Action</h2>
            <div class="bg-white p-8 rounded-lg shadow-lg">
                <div class="space-y-6">
                    <div class="border-l-4 border-blue-500 pl-6">
                        <h3 class="text-xl font-semibold">Phase 1: Préparation (Semaine 1-2)</h3>
                        <ul class="mt-3 space-y-2 text-gray-700">
                            <li>☐ Mettre à jour la page pricing</li>
                            <li>☐ Configurer les produits Stripe</li>
                            <li>☐ Préparer le copywriting</li>
                            <li>☐ Setup analytics</li>
                        </ul>
                    </div>

                    <div class="border-l-4 border-purple-500 pl-6">
                        <h3 class="text-xl font-semibold">Phase 2: Setup A/B Test (Semaine 3-4)</h3>
                        <ul class="mt-3 space-y-2 text-gray-700">
                            <li>☐ Implémenter l'outil de split testing</li>
                            <li>☐ Créer les variantes</li>
                            <li>☐ Lancement soft sur 10% du trafic</li>
                        </ul>
                    </div>

                    <div class="border-l-4 border-green-500 pl-6">
                        <h3 class="text-xl font-semibold">Phase 3: Testing (Semaine 5-8)</h3>
                        <ul class="mt-3 space-y-2 text-gray-700">
                            <li>☐ Monitoring quotidien des métriques</li>
                            <li>☐ Collecte des feedbacks clients</li>
                            <li>☐ Ajustements si nécessaire</li>
                        </ul>
                    </div>

                    <div class="border-l-4 border-red-500 pl-6">
                        <h3 class="text-xl font-semibold">Phase 4: Déploiement (Semaine 9-10)</h3>
                        <ul class="mt-3 space-y-2 text-gray-700">
                            <li>☐ Analyse statistique finale</li>
                            <li>☐ Déploiement de la variante gagnante</li>
                            <li>☐ Monitoring sur 30 jours</li>
                        </ul>
                    </div>
                </div>
            </div>
        </section>
        """

    def generate_markdown_report(self, include_methodology=True, include_action_plan=True):
        """Generate Markdown report"""
        product_name = self.store.get("project_info.product_name", "Votre Produit")
        pricing_plans = self.store.get("optimization.final_pricing_structure.plans", [])

        md_content = f"""# Stratégie de Pricing - {product_name}

Généré le {datetime.now().strftime("%d/%m/%Y à %H:%M")}

## Executive Summary

### Prix Recommandés

"""
        for plan in pricing_plans:
            price = plan.get("price_monthly", 0)
            md_content += f"- **{plan.get('name')}**: {price}€/mois\n"

        md_content += "\n## Détails des Plans\n\n"

        for plan in pricing_plans:
            md_content += f"### {plan.get('name')}\n\n"
            md_content += f"- Prix: {plan.get('price_monthly', 0)}€/mois\n"
            md_content += f"- Segment cible: {plan.get('target_segment', '')}\n"
            md_content += f"- Features:\n"
            for feature in plan.get("features_included", [])[:5]:
                md_content += f"  - {feature}\n"
            md_content += "\n"

        # Write to file
        output_file = self.output_dir / "pricing_strategy_report.md"
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(md_content)

        return str(output_file)

    def _display_summary(self):
        """Display final summary"""
        click.echo("\n" + "="*50)
        click.echo("✓ Agent 7 terminé")
        click.echo("="*50)
        click.echo("\n📊 PRÉSENTATION GÉNÉRÉE\n")

        click.echo("Fichiers créés :")
        click.echo(f"  ✓ Dashboard HTML : output/pricing_dashboard.html")
        click.echo(f"  ✓ Données JSON : output/pricing_data.json")
        click.echo(f"  ✓ Tableaux CSV : output/pricing_tables.csv")

        click.echo("\n🎉 ANALYSE TERMINÉE !")
        click.echo("\n📖 Prochaines étapes :")
        click.echo("  1. Ouvrez output/pricing_dashboard.html dans votre navigateur")
        click.echo("  2. Reviewez les recommandations")
        click.echo("  3. Implémentez votre nouvelle stratégie de pricing")

        click.echo("\n💡 Besoin d'aide ? Consultez le README.md")


def main():
    agent = PresentationAgent()
    agent.run()


if __name__ == "__main__":
    main()
