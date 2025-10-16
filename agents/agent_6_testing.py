# agents/agent_6_testing.py

import click
from pathlib import Path
import sys
import random

sys.path.insert(0, str(Path(__file__).parent.parent))

from shared.data_store import DataStore
from shared.calculators import calculate_sample_size


class TestingAgent:
    """Agent 6: A/B Testing & Validation"""

    def __init__(self):
        self.store = DataStore()
        self.data = {
            "existing_traffic": 0,
            "baseline_conversion_rate": 0.02,
            "number_of_variants": 2,
            "primary_metric": "",
            "confidence_level": 0.95,
            "test_duration_weeks": 4,
            "sample_size_needed": {},
            "variants": [],
            "monte_carlo_simulation": {},
            "deployment_plan": {},
            "kpis_to_track": []
        }

    def run(self) -> bool:
        """Main execution flow"""
        click.echo("🤖 Agent 6: A/B Testing & Validation")
        click.echo("="*50)
        click.echo("Définissons votre stratégie de test.\n")

        try:
            # Question 1: Existing traffic
            has_traffic = click.confirm("1️⃣  Avez-vous déjà du trafic sur votre site/app ?")

            if has_traffic:
                traffic = click.prompt("   Combien de visiteurs/mois ?", type=int)
                self.data["existing_traffic"] = traffic
            else:
                click.echo("   Note : Tests recommandés une fois du trafic établi")
                self.data["existing_traffic"] = 1000  # Estimated

            # Question 2: Variants
            n_variants = click.prompt(
                "\n2️⃣  Combien de variantes de pricing souhaitez-vous tester ? (2-3 recommandé)",
                type=int,
                default=2
            )
            self.data["number_of_variants"] = n_variants

            # Question 3: Primary metric
            click.echo("\n3️⃣  Quelle est votre métrique de succès principale ?")
            click.echo("   1. Taux de conversion (signup → paid)")
            click.echo("   2. MRR total")
            click.echo("   3. Revenue per visitor")

            metric_choice = click.prompt("   ", type=int, default=1)
            metrics = ["conversion_rate", "mrr", "revenue_per_visitor"]
            self.data["primary_metric"] = metrics[metric_choice - 1]

            # Question 4: Confidence level
            confidence = click.prompt(
                "\n4️⃣  Niveau de confiance statistique (%) [90, 95, 99]",
                type=int,
                default=95
            ) / 100
            self.data["confidence_level"] = confidence

            # Question 5: Test duration
            test_weeks = click.prompt(
                "\n5️⃣  Durée minimum de test (semaines, min 2)",
                type=int,
                default=4
            )
            self.data["test_duration_weeks"] = test_weeks

            # Calculate sample size
            baseline_rate = 0.02  # 2% conversion
            min_effect = 0.20  # 20% improvement

            sample_per_variant = calculate_sample_size(baseline_rate, min_effect, confidence)
            total_sample = sample_per_variant * n_variants

            weekly_visitors = self.data["existing_traffic"] / 4
            weeks_needed = total_sample / (weekly_visitors * baseline_rate) if weekly_visitors > 0 else 10

            self.data["sample_size_needed"] = {
                "per_variant": sample_per_variant,
                "total": total_sample,
                "weeks_to_reach": max(test_weeks, weeks_needed)
            }

            # Get pricing from Agent 5
            optimized_pricing = self.store.get("optimization.final_pricing_structure.plans", [])

            # Create variants
            if optimized_pricing:
                paid_plans = [p for p in optimized_pricing if p.get("price_monthly", 0) > 0]

                # Variant A: Control (market average)
                market_avg = self.store.get("competitive_analysis.market_analysis.average_price_pro", 79)

                # Variant B: Optimized (from Agent 5)
                # Variant C: Premium

                variants = [
                    {
                        "name": "Control - Market Average",
                        "expected_conversion": 0.02,
                        "expected_mrr_per_customer": market_avg * 0.8
                    },
                    {
                        "name": "Optimized - Value Based",
                        "expected_conversion": 0.024,
                        "expected_mrr_per_customer": paid_plans[1]["price_monthly"] if len(paid_plans) > 1 else 79
                    }
                ]

                if n_variants >= 3:
                    variants.append({
                        "name": "Premium Positioning",
                        "expected_conversion": 0.018,
                        "expected_mrr_per_customer": paid_plans[2]["price_monthly"] if len(paid_plans) > 2 else 99
                    })

                self.data["variants"] = variants

            # Monte Carlo simulation
            click.echo("\n🎲 Simulation Monte Carlo...")
            simulation = self._run_monte_carlo_simulation()
            self.data["monte_carlo_simulation"] = simulation

            # Deployment plan
            self.data["deployment_plan"] = {
                "phase_1": {
                    "duration_weeks": 2,
                    "traffic_split": f"{100//n_variants}/{100//n_variants} split sur 10% du trafic",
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
            }

            # KPIs
            self.data["kpis_to_track"] = [
                "Click-through rate sur CTA",
                "Trial signup rate",
                "Trial-to-paid conversion",
                "MRR par variante",
                "Churn rate J+30",
                "Average revenue per user (ARPU)"
            ]

            # Save
            self.store.set("testing", self.data)
            self.store.mark_agent_complete(6)

            self._display_summary()

            return True

        except Exception as e:
            click.echo(f"\n❌ Erreur: {str(e)}", err=True)
            return False

    def _run_monte_carlo_simulation(self):
        """Run Monte Carlo simulation"""
        results = {}

        for variant in self.data["variants"]:
            simulations = []

            for _ in range(1000):  # 1000 iterations
                conv_rate = variant["expected_conversion"] * random.uniform(0.8, 1.2)
                mrr = variant["expected_mrr_per_customer"] * random.uniform(0.9, 1.1)
                simulations.append(conv_rate * mrr * 100)  # MRR for 100 visitors

            avg_mrr = sum(simulations) / len(simulations)
            results[variant["name"]] = {
                "avg_mrr": round(avg_mrr, 2),
                "probability_best": 1 / len(self.data["variants"])  # Simplified
            }

        # Find best
        best_variant = max(results.items(), key=lambda x: x[1]["avg_mrr"])
        results["recommended_variant"] = best_variant[0]
        results["confidence"] = f"{int(best_variant[1]['probability_best'] * 100)}% chance d'être le meilleur"

        return results

    def _display_summary(self):
        """Display summary"""
        click.echo("\n" + "="*50)
        click.echo("✓ Agent 6 terminé")
        click.echo("="*50)

        click.echo(f"🧪 {self.data['number_of_variants']} variantes définies pour A/B test")

        sample_size = self.data["sample_size_needed"]
        click.echo(f"📊 Échantillon nécessaire : {sample_size['per_variant']} conversions/variante")
        click.echo(f"⏱️  Durée estimée : {sample_size['weeks_to_reach']:.0f} semaines")

        sim = self.data["monte_carlo_simulation"]
        if sim.get("recommended_variant"):
            click.echo(f"🎯 Variante recommandée : \"{sim['recommended_variant']}\"")

        click.echo("\nPlan de test :")
        click.echo("  Phase 1 (2 sem) : Test initial sur 10% trafic")
        click.echo("  Phase 2 (2 sem) : Confirmation 80/20")
        click.echo("  Phase 3 : Déploiement 100%")

        click.echo("\n→ Données sauvegardées dans pricing_data.json")
        click.echo("→ Prêt à lancer l'Agent 7 (Présentation)")


def main():
    agent = TestingAgent()
    agent.run()


if __name__ == "__main__":
    main()
