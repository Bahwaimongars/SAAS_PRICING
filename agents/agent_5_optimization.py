# agents/agent_5_optimization.py

import click
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from shared.data_store import DataStore
from shared.calculators import apply_charm_pricing, calculate_good_better_best_ratios, calculate_gross_margin


class OptimizationAgent:
    """Agent 5: Pricing Optimization"""

    def __init__(self):
        self.store = DataStore()
        self.data = {
            "pricing_strategy": "",
            "pricing_model": "",
            "number_of_plans": 0,
            "freemium": {},
            "annual_discount": 0,
            "psychological_tactics": [],
            "final_pricing_structure": {}
        }

    def run(self) -> bool:
        """Main execution flow"""
        click.echo("🤖 Agent 5: Pricing Optimization")
        click.echo("="*50)
        click.echo("Optimisons votre structure tarifaire.\n")

        try:
            # Question 1: Freemium
            has_freemium = click.confirm("1️⃣  Voulez-vous offrir un plan gratuit (freemium) ?")

            if has_freemium:
                max_users = click.prompt("   Limitation : max utilisateurs", type=int, default=2)
                self.data["freemium"] = {
                    "enabled": True,
                    "limitations": {
                        "max_users": max_users,
                        "features": ["basic_features"],
                        "monthly_usage": 100
                    }
                }

            # Question 2: Strategy
            click.echo("\n2️⃣  Quelle est votre stratégie de pricing préférée ?")
            click.echo("   1. Penetration pricing (prix bas pour acquérir)")
            click.echo("   2. Value-based pricing (basé sur valeur)")
            click.echo("   3. Competitive pricing (aligné concurrence)")
            click.echo("   4. Premium pricing (haut de gamme)")

            strategy_choice = click.prompt("   ", type=int, default=2)
            strategies = ["penetration", "value_based", "competitive", "premium"]
            self.data["pricing_strategy"] = strategies[strategy_choice - 1]

            # Question 3: Number of plans
            n_plans = click.prompt(
                "\n3️⃣  Combien de plans tarifaires ? (recommandé : 3-4)",
                type=int,
                default=4
            )
            self.data["number_of_plans"] = n_plans

            # Question 4: Pricing model
            click.echo("\n4️⃣  Modèle de pricing :")
            click.echo("   1. Per-user (par utilisateur)")
            click.echo("   2. Flat rate (forfaitaire)")
            click.echo("   3. Usage-based (à l'usage)")

            model_choice = click.prompt("   ", type=int, default=1)
            models = ["per_user", "flat_rate", "usage_based"]
            self.data["pricing_model"] = models[model_choice - 1]

            # Question 5: Annual discount
            has_annual = click.confirm("\n5️⃣  Offrez-vous une réduction pour l'abonnement annuel ?")

            if has_annual:
                annual_discount = click.prompt(
                    "   Quel pourcentage ? (standard : 15-20%)",
                    type=float,
                    default=20.0
                ) / 100
                self.data["annual_discount"] = annual_discount
            else:
                self.data["annual_discount"] = 0

            # Question 6: Psychological tactics
            click.echo("\n6️⃣  Tactiques psychologiques de pricing :")
            use_charm = click.confirm("   Charm pricing (29€ au lieu de 30€) ?", default=True)
            use_anchoring = click.confirm("   Anchoring (plan cher pour valoriser médian) ?", default=True)

            if use_charm:
                self.data["psychological_tactics"].append("charm_pricing")
            if use_anchoring:
                self.data["psychological_tactics"].append("anchoring")

            # Get data from previous agents
            segments = self.store.get("segmentation.target_segments", [])
            features = self.store.get("segmentation.feature_mapping", {})
            variable_cost = self.store.get("cost_analysis.variable_costs_per_user.total", 3.0)

            # Create pricing structure
            plans = []

            if has_freemium:
                plans.append({
                    "name": "Free",
                    "price_monthly": 0,
                    "price_yearly": 0,
                    "target_segment": "Trial users",
                    "features_included": features.get("core_features", [])[:2],
                    "limitations": "2 users max",
                    "cta": "Start Free"
                })

            # Get optimal prices from segmentation
            if segments:
                base_prices = [seg["willingness_to_pay"]["optimal"] for seg in segments[:3]]
            else:
                base_prices = []

            # Ensure we have enough base prices for all plans
            # Generate prices with proper progression if not enough segments
            num_paid_plans = n_plans - (1 if has_freemium else 0)

            if len(base_prices) < num_paid_plans:
                # Get market average from competitive analysis as fallback
                market_avg = self.store.get("competitive_analysis.market_analysis.average_price_pro", 79)

                # Generate a logical price progression
                if len(base_prices) == 0:
                    # No segments defined, use default progression
                    base_prices = [29, 79, 199, 499][:num_paid_plans]
                elif len(base_prices) == 1:
                    # Only one segment, create progression from it
                    single_price = base_prices[0]
                    base_prices = [
                        single_price * 0.4,  # Starter ~40% of optimal
                        single_price,         # Professional at optimal
                        single_price * 2.5,   # Business 2.5x
                        single_price * 6      # Enterprise 6x
                    ][:num_paid_plans]
                else:
                    # Extrapolate additional prices
                    while len(base_prices) < num_paid_plans:
                        base_prices.append(base_prices[-1] * 2.5)

            # Ensure base_prices only has what we need
            base_prices = base_prices[:num_paid_plans]

            # Sort to ensure ascending order
            base_prices = sorted(base_prices)

            # Apply charm pricing
            if use_charm:
                base_prices = [apply_charm_pricing(p) for p in base_prices]

            # Create paid plans
            plan_names = ["Starter", "Professional", "Business", "Enterprise"]

            for i in range(num_paid_plans):
                price = base_prices[i]

                plan = {
                    "name": plan_names[i],
                    "price_monthly": price,
                    "price_yearly": price * 12 * (1 - self.data["annual_discount"]) if self.data["annual_discount"] > 0 else price * 12,
                    "yearly_savings": f"{int(self.data['annual_discount'] * 100)}% de réduction" if self.data["annual_discount"] > 0 else "",
                    "target_segment": segments[i]["name"] if i < len(segments) else "All users",
                    "features_included": features.get("core_features", []) + features.get("premium_features", [])[:i+1],
                    "limitations": f"{[5, 20, 50][i]} users max" if i < 3 else "Unlimited",
                    "margin": calculate_gross_margin(price, variable_cost) / 100,
                    "cta": "Start Trial"
                }

                if i == 1:  # Professional plan
                    plan["badge"] = "Most Popular"

                plans.append(plan)

            self.data["final_pricing_structure"] = {
                "plans": plans,
                "price_ratio_analysis": self._analyze_ratios(plans)
            }

            # Save
            self.store.set("optimization", self.data)
            self.store.mark_agent_complete(5)

            self._display_summary()

            return True

        except Exception as e:
            click.echo(f"\n❌ Erreur: {str(e)}", err=True)
            return False

    def _analyze_ratios(self, plans):
        """Analyze price ratios between plans"""
        paid_plans = [p for p in plans if p["price_monthly"] > 0]
        if len(paid_plans) < 2:
            return {}

        prices = [p["price_monthly"] for p in paid_plans[:3]]
        ratios = calculate_good_better_best_ratios(prices)

        return {
            **ratios,
            "status": "Well balanced" if ratios.get("is_optimal") else "Review ratios"
        }

    def _display_summary(self):
        """Display summary"""
        click.echo("\n" + "="*50)
        click.echo("✓ Agent 5 terminé")
        click.echo("="*50)

        plans = self.data["final_pricing_structure"]["plans"]
        click.echo(f"📋 Structure tarifaire optimisée : {len(plans)} plans")

        # Show pricing
        prices_str = " → ".join([
            f"{p['price_monthly']}€" if p['price_monthly'] > 0 else "Free"
            for p in plans
        ])
        click.echo(f"💰 {prices_str}")

        # Find most popular
        popular = [p for p in plans if p.get("badge") == "Most Popular"]
        if popular:
            p = popular[0]
            margin_pct = int(p.get("margin", 0) * 100)
            click.echo(f"🎯 Plan recommandé : {p['name']} ({p['price_monthly']}€) - Marge {margin_pct}%")

        # Tactics
        if self.data["psychological_tactics"]:
            tactics_str = ", ".join(self.data["psychological_tactics"])
            click.echo(f"🧠 Tactiques appliquées : {tactics_str}")

        click.echo("\n→ Données sauvegardées dans pricing_data.json")
        click.echo("→ Prêt à lancer l'Agent 6")


def main():
    agent = OptimizationAgent()
    agent.run()


if __name__ == "__main__":
    main()
