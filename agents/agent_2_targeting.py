# agents/agent_2_targeting.py

import click
from typing import Dict, List
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from shared.data_store import DataStore
from shared.calculators import calculate_value_based_price


class TargetingAgent:
    """Agent 2: Target Audience & Value Proposition"""

    def __init__(self):
        self.store = DataStore()
        self.data = {
            "target_segments": [],
            "value_proposition": {},
            "feature_mapping": {}
        }

    def run(self) -> bool:
        """Main execution flow for Agent 2"""
        click.echo("🤖 Agent 2: Target Audience & Value Proposition")
        click.echo("="*50)
        click.echo("Définissons vos segments de clientèle et votre proposition de valeur.\n")

        try:
            # Question 1: Target segments
            click.echo("1️⃣  Qui sont vos clients cibles principaux ?")
            click.echo("   1. Freelances / Indépendants")
            click.echo("   2. Petites équipes (2-10)")
            click.echo("   3. PME (11-50)")
            click.echo("   4. Entreprises (51-200)")
            click.echo("   5. Grandes entreprises (200+)")

            segments_input = click.prompt(
                "\n   Sélectionnez (ex: 1,2,3 ou 'tous')",
                type=str
            )

            segment_mapping = {
                "1": {"name": "Freelances", "size": "individual"},
                "2": {"name": "Petites équipes", "size": "small"},
                "3": {"name": "PME", "size": "medium"},
                "4": {"name": "Entreprises", "size": "large"},
                "5": {"name": "Grandes entreprises", "size": "enterprise"}
            }

            selected_segments = []
            if segments_input.lower() == "tous":
                selected_segments = list(segment_mapping.values())
            else:
                for seg in segments_input.split(','):
                    seg = seg.strip()
                    if seg in segment_mapping:
                        selected_segments.append(segment_mapping[seg])

            # Question 2: Problems solved per segment
            for segment in selected_segments:
                click.echo(f"\n2️⃣  Pour les {segment['name']}, quel problème majeur résolvez-vous ?")
                problem = click.prompt("   Problème", type=str)

                # Question 3: Measurable value
                click.echo(f"\n3️⃣  Quelle est la valeur mesurable pour les {segment['name']} ?")
                click.echo("   a. Temps économisé par semaine (heures)")
                time_saved = click.prompt("   ", type=float, default=0.0)

                click.echo("   b. Argent économisé/gagné par an (€)")
                money_value = click.prompt("   ", type=float, default=0.0)

                # Question 4: ROI estimé
                click.echo(f"\n4️⃣  Quel est le ROI estimé après 6 mois pour les {segment['name']} ?")
                click.echo("   1. 2x l'investissement")
                click.echo("   2. 5x l'investissement")
                click.echo("   3. 10x+ l'investissement")
                click.echo("   4. Je ne sais pas encore")
                roi_choice = click.prompt("   ", type=int, default=2)
                roi_multiplier = [2, 5, 10, 3][roi_choice - 1]

                # Question 7: Decision maker
                click.echo(f"\n7️⃣  Quel est le profil de décideur pour les {segment['name']} ?")
                decision_maker = click.prompt(
                    "   (ex: Fondateur, VP Marketing, CTO)",
                    type=str,
                    default="Fondateur"
                )

                # Calculate willingness to pay
                value_in_euros = money_value or (time_saved * 40 * 52)  # Rough hourly rate estimate
                optimal_price = calculate_value_based_price(value_in_euros, 0.3)

                segment_data = {
                    "name": segment["name"],
                    "size": segment["size"],
                    "problems": [problem],
                    "value_delivered": f"Économise {time_saved}h/semaine" if time_saved > 0 else f"Génère {money_value}€/an",
                    "value_in_euros": value_in_euros,
                    "willingness_to_pay": {
                        "min": max(optimal_price * 0.5, 10),
                        "optimal": optimal_price,
                        "max": optimal_price * 2
                    },
                    "roi_multiplier": roi_multiplier,
                    "decision_maker": decision_maker,
                    "technical_maturity": "intermediate"
                }

                self.data["target_segments"].append(segment_data)

            # Question 5: Key differentiators
            click.echo("\n5️⃣  Quelles sont vos 3-5 fonctionnalités clés qui différencient votre produit ?")
            features = []
            for i in range(5):
                feature = click.prompt(f"   Feature {i+1}", type=str, default="")
                if feature:
                    features.append(feature)
                else:
                    break

            # Question 6: Premium features
            click.echo("\n6️⃣  Y a-t-il des fonctionnalités premium pour les plans supérieurs ?")
            premium_features = []
            if click.confirm("   Oui ?", default=True):
                for i in range(5):
                    feature = click.prompt(f"   Premium feature {i+1}", type=str, default="")
                    if feature:
                        premium_features.append(feature)
                    else:
                        break

            # Store feature mapping
            self.data["feature_mapping"] = {
                "core_features": features[:3] if len(features) >= 3 else features,
                "premium_features": premium_features,
                "enterprise_features": premium_features[-2:] if len(premium_features) >= 2 else []
            }

            # Core value proposition
            product_name = self.store.get("project_info.product_name", "Votre produit")
            core_value = f"{product_name} automatise et optimise les processus"

            self.data["value_proposition"] = {
                "core_value": core_value,
                "measurable_impact": "Gain de productivité significatif",
                "key_differentiators": features
            }

            # Save data
            self.store.set("segmentation", self.data)
            self.store.mark_agent_complete(2)

            # Display summary
            self._display_summary()

            return True

        except Exception as e:
            click.echo(f"\n❌ Erreur: {str(e)}", err=True)
            return False

    def _display_summary(self):
        """Display summary of analysis"""
        click.echo("\n" + "="*50)
        click.echo("✓ Agent 2 terminé")
        click.echo("="*50)

        n_segments = len(self.data["target_segments"])
        click.echo(f"👥 {n_segments} segments identifiés")

        if self.data["target_segments"]:
            # Show WTP range
            all_wtp = [seg["willingness_to_pay"]["optimal"] for seg in self.data["target_segments"]]
            min_wtp = min(all_wtp)
            max_wtp = max(all_wtp)

            click.echo(f"🎯 Willingness to pay : {min_wtp:.0f}€ → {max_wtp:.0f}€")

            # Show value
            for seg in self.data["target_segments"]:
                if seg["value_in_euros"] > 0:
                    click.echo(f"💎 Valeur estimée ({seg['name']}): {seg['value_in_euros']:.0f}€/an")
                    break

        click.echo("\n→ Données sauvegardées dans pricing_data.json")
        click.echo("→ Prêt à lancer l'Agent 3")


def main():
    """Test the agent standalone"""
    agent = TargetingAgent()
    agent.run()


if __name__ == "__main__":
    main()
