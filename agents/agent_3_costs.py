# agents/agent_3_costs.py

import click
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from shared.data_store import DataStore
from shared.calculators import calculate_breakeven_users, calculate_gross_margin


class CostAnalysisAgent:
    """Agent 3: Cost Analysis"""

    def __init__(self):
        self.store = DataStore()
        self.data = {
            "fixed_costs_monthly": {},
            "variable_costs_per_user": {},
            "breakeven_analysis": {},
            "margin_targets": {},
            "scalability": []
        }

    def run(self) -> bool:
        """Main execution flow for Agent 3"""
        click.echo("🤖 Agent 3: Cost Analysis")
        click.echo("="*50)
        click.echo("Calculons vos coûts et marges.\n")

        try:
            # Question 1: Infrastructure costs
            infra_cost = click.prompt(
                "1️⃣  Coût mensuel d'infrastructure cloud (serveurs, DB, CDN) en €",
                type=float,
                default=500.0
            )

            # Question 2: Variable infrastructure
            scales_with_users = click.confirm("\n2️⃣  Ce coût évolue-t-il avec le nombre d'utilisateurs ?")
            variable_infra = 0.0
            if scales_with_users:
                variable_infra = click.prompt(
                    "   Coût additionnel par tranche de 100 utilisateurs (€)",
                    type=float,
                    default=50.0
                ) / 100

            # Question 3: API costs
            api_costs = {}
            if click.confirm("\n3️⃣  Utilisez-vous des APIs payantes (OpenAI, Stripe, SendGrid, etc.) ?"):
                while True:
                    api_name = click.prompt("   Nom de l'API", type=str, default="")
                    if not api_name:
                        break
                    cost_per_user = click.prompt(f"   Coût par utilisateur/mois pour {api_name} (€)", type=float)
                    api_costs[api_name] = cost_per_user

                    if not click.confirm("   Ajouter une autre API ?"):
                        break

            # Question 4: Team size
            team_size = click.prompt("\n4️⃣  Combien de personnes dans votre équipe ?", type=int, default=3)

            # Question 5: Salaries (optional)
            avg_salary = 0.0
            if click.confirm("\n5️⃣  Voulez-vous inclure les salaires dans l'analyse ?"):
                avg_salary = click.prompt("   Salaire mensuel moyen par personne (€)", type=float, default=4000.0)

            # Question 6: Support time
            support_hours = click.prompt(
                "\n6️⃣  Heures de support estimées par client/mois",
                type=float,
                default=2.0
            )

            # Question 7: Other costs
            other_costs = 0.0
            if click.confirm("\n7️⃣  Avez-vous d'autres coûts récurrents (licences, marketing, etc.) ?"):
                other_costs = click.prompt("   Total mensuel (€)", type=float, default=500.0)

            # Question 8: Churn rate
            churn_rate = click.prompt(
                "\n8️⃣  Taux de churn mensuel estimé (%) [5% par défaut]",
                type=float,
                default=5.0
            ) / 100

            # Calculate costs
            total_fixed = infra_cost + (avg_salary * team_size) + other_costs
            self.data["fixed_costs_monthly"] = {
                "infrastructure": infra_cost,
                "team_salaries": avg_salary * team_size,
                "other": other_costs,
                "total": total_fixed
            }

            # Variable costs
            total_variable = variable_infra + sum(api_costs.values()) + (support_hours * 50)  # 50€/h support rate
            self.data["variable_costs_per_user"] = {
                **api_costs,
                "infrastructure_variable": variable_infra,
                "support_time": support_hours * 50,
                "total": total_variable
            }

            # Breakeven analysis
            test_prices = [29, 49, 79, 99, 199]
            self.data["breakeven_analysis"] = {
                f"at_{price}_eur": calculate_breakeven_users(total_fixed, price, total_variable)
                for price in test_prices
            }

            # Margin targets
            min_price_70_margin = total_variable / 0.3  # 70% margin means cost is 30%
            min_price_80_margin = total_variable / 0.2  # 80% margin means cost is 20%

            self.data["margin_targets"] = {
                "minimum_price_for_70_margin": min_price_70_margin,
                "recommended_price_for_80_margin": min_price_80_margin
            }

            # Scalability analysis
            user_counts = [100, 250, 500, 1000, 2500]
            for users in user_counts:
                cost_per_user = (total_fixed / users) + total_variable
                profitable_at_49 = (49 - cost_per_user) > 0

                self.data["scalability"].append({
                    "users": users,
                    "cost_per_user": cost_per_user,
                    "profitable_at_49eur": profitable_at_49
                })

            # Store churn
            self.data["churn_rate"] = churn_rate

            # Save data
            self.store.set("cost_analysis", self.data)
            self.store.mark_agent_complete(3)

            # Display summary
            self._display_summary()

            return True

        except Exception as e:
            click.echo(f"\n❌ Erreur: {str(e)}", err=True)
            return False

    def _display_summary(self):
        """Display summary"""
        click.echo("\n" + "="*50)
        click.echo("✓ Agent 3 terminé")
        click.echo("="*50)

        fixed = self.data["fixed_costs_monthly"]["total"]
        variable = self.data["variable_costs_per_user"]["total"]

        click.echo(f"💰 Coûts fixes : {fixed:,.0f}€/mois")
        click.echo(f"📊 Coût variable : {variable:.2f}€/user")

        margin_70 = self.data["margin_targets"]["minimum_price_for_70_margin"]
        click.echo(f"⚖️  Prix minimum pour 70% marge : {margin_70:.2f}€")

        breakeven_49 = self.data["breakeven_analysis"].get("at_49_eur", 0)
        if breakeven_49 != float('inf'):
            click.echo(f"🎯 Seuil de rentabilité à 49€ : {breakeven_49:.0f} clients")

        click.echo("\n→ Données sauvegardées dans pricing_data.json")
        click.echo("→ Prêt à lancer l'Agent 4")


def main():
    """Test the agent standalone"""
    agent = CostAnalysisAgent()
    agent.run()


if __name__ == "__main__":
    main()
