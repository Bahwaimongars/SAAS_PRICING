# agents/agent_4_modeling.py

import click
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from shared.data_store import DataStore
from shared.calculators import calculate_mrr, calculate_arr, project_growth, calculate_ltv


class FinancialModelingAgent:
    """Agent 4: Financial Modeling"""

    def __init__(self):
        self.store = DataStore()
        self.data = {
            "assumptions": {},
            "scenarios": [],
            "sensitivity_analysis": {},
            "recommended_scenario": ""
        }

    def run(self) -> bool:
        """Main execution flow"""
        click.echo("🤖 Agent 4: Financial Modeling")
        click.echo("="*50)
        click.echo("Créons vos projections financières.\n")

        try:
            # Get inputs
            initial_customers = click.prompt(
                "1️⃣  Combien de clients espérez-vous acquérir le premier mois ?",
                type=int,
                default=50
            )

            growth_rate = click.prompt(
                "2️⃣  Taux de croissance mensuel espéré (%) [10-30%]",
                type=float,
                default=15.0
            ) / 100

            projection_months = click.prompt(
                "3️⃣  Sur combien de mois voulez-vous projeter ?",
                type=int,
                default=12
            )

            # Plan distribution
            click.echo("\n4️⃣  Distribution des clients entre les plans :")
            basic_pct = click.prompt("   % Basic/Starter", type=float, default=50.0) / 100
            pro_pct = click.prompt("   % Pro/Professional", type=float, default=30.0) / 100
            business_pct = click.prompt("   % Business", type=float, default=15.0) / 100
            enterprise_pct = 1 - (basic_pct + pro_pct + business_pct)

            cac = click.prompt(
                "\n6️⃣  Coût d'Acquisition Client (CAC) estimé (€)",
                type=float,
                default=150.0
            )

            lifetime_months = click.prompt(
                "7️⃣  Durée de vie client moyenne estimée (mois)",
                type=int,
                default=24
            )

            # Store assumptions
            self.data["assumptions"] = {
                "initial_customers": initial_customers,
                "growth_rate": growth_rate,
                "churn_rate": self.store.get("cost_analysis.churn_rate", 0.05),
                "cac": cac,
                "avg_lifetime_months": lifetime_months,
                "plan_distribution": {
                    "basic": basic_pct,
                    "pro": pro_pct,
                    "business": business_pct,
                    "enterprise": enterprise_pct
                }
            }

            # Create scenarios
            scenarios = [
                {"name": "Volume Strategy", "basic": 19, "pro": 49, "business": 99, "enterprise": 299},
                {"name": "Balanced Strategy", "basic": 29, "pro": 79, "business": 199, "enterprise": 499},
                {"name": "Premium Strategy", "basic": 39, "pro": 99, "business": 249, "enterprise": 699},
            ]

            for scenario in scenarios:
                projections = []
                customers = initial_customers

                for month in range(1, projection_months + 1):
                    # Calculate MRR
                    plan_prices = {
                        "basic": scenario["basic"],
                        "pro": scenario["pro"],
                        "business": scenario["business"],
                        "enterprise": scenario["enterprise"]
                    }

                    mrr = calculate_mrr(customers, self.data["assumptions"]["plan_distribution"], plan_prices)
                    arr = calculate_arr(mrr)

                    # Calculate average price
                    avg_price = (
                        basic_pct * scenario["basic"] +
                        pro_pct * scenario["pro"] +
                        business_pct * scenario["business"] +
                        enterprise_pct * scenario["enterprise"]
                    )

                    ltv = calculate_ltv(avg_price, lifetime_months, 0.85)  # 85% gross margin
                    cac_ltv_ratio = ltv / cac if cac > 0 else 0

                    projections.append({
                        "month": month,
                        "customers": int(customers),
                        "mrr": round(mrr, 2),
                        "arr": round(arr, 2),
                        "ltv": round(ltv, 2),
                        "cac_ltv_ratio": round(cac_ltv_ratio, 2)
                    })

                    # Grow customers
                    customers = customers * (1 + growth_rate) * (1 - self.data["assumptions"]["churn_rate"])

                scenario_data = {
                    "name": scenario["name"],
                    "pricing": scenario,
                    "projections": projections,
                    "year_1_mrr": projections[-1]["mrr"] if projections else 0
                }

                self.data["scenarios"].append(scenario_data)

            # Recommend best scenario
            best_scenario = max(self.data["scenarios"], key=lambda x: x["year_1_mrr"])
            self.data["recommended_scenario"] = best_scenario["name"]

            # Save
            self.store.set("financial_modeling", self.data)
            self.store.mark_agent_complete(4)

            self._display_summary()

            return True

        except Exception as e:
            click.echo(f"\n❌ Erreur: {str(e)}", err=True)
            return False

    def _display_summary(self):
        """Display summary"""
        click.echo("\n" + "="*50)
        click.echo("✓ Agent 4 terminé")
        click.echo("="*50)

        click.echo(f"📈 {len(self.data['scenarios'])} scénarios modélisés")
        click.echo(f"🏆 Scénario recommandé : {self.data['recommended_scenario']}")

        # Show best scenario details
        best = [s for s in self.data["scenarios"] if s["name"] == self.data["recommended_scenario"]][0]
        if best and best["projections"]:
            last_month = best["projections"][-1]
            click.echo(f"   → MRR mois 12 : {last_month['mrr']:,.0f}€")
            click.echo(f"   → Clients : {last_month['customers']}")
            click.echo(f"   → CAC/LTV : 1:{last_month['cac_ltv_ratio']:.1f}")

        click.echo("\n→ Données sauvegardées dans pricing_data.json")
        click.echo("→ Prêt à lancer l'Agent 5")


def main():
    agent = FinancialModelingAgent()
    agent.run()


if __name__ == "__main__":
    main()
