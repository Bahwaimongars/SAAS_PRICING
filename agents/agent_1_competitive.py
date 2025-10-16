# agents/agent_1_competitive.py

import click
import json
from datetime import datetime
from typing import Dict, List, Optional
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from shared.data_store import DataStore
from shared.validators import validate_url, validate_competitors_list, parse_competitors_from_input, sanitize_competitor_name
from shared.calculators import calculate_average, calculate_median, calculate_std_dev
from shared.scrapers import (
    extract_prices_from_text,
    detect_pricing_model,
    detect_free_trial,
    categorize_plan_tier,
    extract_company_name_from_url
)


class CompetitiveAgent:
    """Agent 1: Competitive Intelligence - Collect and analyze competitor pricing data"""

    def __init__(self):
        self.store = DataStore()
        self.data = {
            "competitors": [],
            "market_analysis": {},
            "scraped_at": datetime.now().isoformat()
        }

    def run(self) -> bool:
        """Main execution flow for Agent 1"""
        click.echo("🤖 Agent 1: Competitive Intelligence")
        click.echo("="*50)
        click.echo("Je vais vous aider à analyser vos concurrents.\n")

        try:
            # Question 1: Product name
            product_name = click.prompt("1️⃣  Quel est le nom de votre produit SaaS ?", type=str)
            self.store.set("project_info.product_name", product_name)

            # Question 2: Product description
            product_desc = click.prompt(
                "2️⃣  Décrivez en une phrase ce que fait votre produit",
                type=str
            )
            self.store.set("project_info.product_description", product_desc)

            # Question 3: Category
            category = click.prompt(
                "3️⃣  Quelle est votre catégorie de SaaS ?\n   (ex: CRM, Project Management, Analytics, etc.)",
                type=str
            )
            self.store.set("project_info.category", category)

            # Question 4: Direct competitors
            click.echo("\n4️⃣  Listez 5 à 10 concurrents directs")
            click.echo("   (séparés par des virgules, ex: Asana, Monday, Trello)")
            competitors_str = click.prompt("   Concurrents", type=str)

            competitors = parse_competitors_from_input(competitors_str)

            if not validate_competitors_list(competitors, min_count=3):
                click.echo("⚠️  Au moins 3 concurrents sont requis.", err=True)
                return False

            # Question 5: Indirect competitors
            has_indirect = click.confirm("\n5️⃣  Voulez-vous inclure des concurrents indirects ?")

            indirect_competitors = []
            if has_indirect:
                indirect_str = click.prompt("   Listez 3-5 concurrents indirects", type=str)
                indirect_competitors = parse_competitors_from_input(indirect_str)
                competitors.extend(indirect_competitors)

            # Question 6: Custom pricing URLs
            click.echo("\n6️⃣  Avez-vous des URLs spécifiques de pages pricing à analyser ?")
            custom_urls_str = click.prompt("   (optionnel, appuyez sur Entrée pour skip)", default="", show_default=False)

            custom_urls = {}
            if custom_urls_str:
                # Parse URLs if provided
                for entry in custom_urls_str.split(','):
                    entry = entry.strip()
                    if validate_url(entry):
                        company_name = extract_company_name_from_url(entry)
                        custom_urls[company_name] = entry

            # Process competitors
            click.echo("\n🔍 Analyse des concurrents en cours...")
            click.echo("="*50)

            with click.progressbar(
                competitors,
                label="Scraping des données",
                item_show_func=lambda x: x if x else ""
            ) as bar:
                for competitor in bar:
                    competitor_data = self._analyze_competitor(
                        competitor,
                        custom_urls.get(competitor)
                    )
                    if competitor_data:
                        self.data["competitors"].append(competitor_data)

            # Analyze market
            click.echo("\n📊 Analyse du marché...")
            self.data["market_analysis"] = self._analyze_market()

            # Save data
            self.store.set("competitive_analysis", self.data)
            self.store.mark_agent_complete(1)

            # Display summary
            self._display_summary()

            return True

        except Exception as e:
            click.echo(f"\n❌ Erreur: {str(e)}", err=True)
            return False

    def _analyze_competitor(self, competitor_name: str, custom_url: Optional[str] = None) -> Optional[Dict]:
        """Analyze a single competitor with automatic scraping"""
        try:
            from playwright.sync_api import sync_playwright
            import time

            click.echo(f"\n🔍 Scraping: {competitor_name}")

            # Try automatic scraping first
            scraped_data = self._scrape_competitor_page(competitor_name, custom_url)

            if scraped_data:
                click.echo(f"   ✓ Données récupérées automatiquement")
                return scraped_data

            # Fallback to manual entry if scraping fails
            click.echo(f"   ⚠️  Scraping automatique échoué, saisie manuelle nécessaire")

            if click.confirm(f"   Voulez-vous entrer les données manuellement pour {competitor_name} ?", default=True):
                return self._manual_competitor_entry(competitor_name, custom_url)
            else:
                click.echo(f"   ⏭️  Skip {competitor_name}")
                return None

        except Exception as e:
            click.echo(f"   ❌ Erreur pour {competitor_name}: {str(e)}")
            return None

    def _scrape_competitor_page(self, competitor_name: str, custom_url: Optional[str]) -> Optional[Dict]:
        """Scrape competitor pricing page using Playwright"""
        try:
            from playwright.sync_api import sync_playwright
            import time

            # Determine URL to scrape
            if custom_url:
                url = custom_url
            else:
                # Try common pricing page patterns
                base_name = sanitize_competitor_name(competitor_name).lower()
                possible_urls = [
                    f"https://{base_name}.com/pricing",
                    f"https://www.{base_name}.com/pricing",
                    f"https://{base_name}.com/plans",
                    f"https://www.{base_name}.com/plans",
                ]
                url = possible_urls[0]

            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                context = browser.new_context(
                    user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                )
                page = context.new_page()

                # Set timeout and navigate
                page.set_default_timeout(15000)
                try:
                    response = page.goto(url, wait_until='domcontentloaded')
                    if response.status >= 400:
                        browser.close()
                        return None
                except Exception:
                    browser.close()
                    return None

                # Wait a bit for dynamic content
                time.sleep(2)

                # Get page content
                content = page.content()
                text_content = page.inner_text('body')

                # Extract pricing information
                plans = self._extract_plans_from_page(page, text_content)

                # Detect pricing model and trial
                pricing_model = detect_pricing_model(text_content)
                has_trial, trial_days = detect_free_trial(text_content)

                browser.close()

                if not plans:
                    return None

                return {
                    "name": competitor_name,
                    "url": url,
                    "plans": plans,
                    "pricing_model": pricing_model,
                    "has_free_trial": has_trial,
                    "trial_duration_days": trial_days,
                    "scraped_at": datetime.now().isoformat()
                }

        except Exception as e:
            return None

    def _extract_plans_from_page(self, page, text_content: str) -> List[Dict]:
        """Extract pricing plans from page"""
        plans = []

        try:
            # Extract all prices
            prices = extract_prices_from_text(text_content)

            if not prices:
                return []

            # Try to find plan names and match with prices
            # Look for common pricing card patterns
            pricing_cards = page.query_selector_all('[class*="pricing"], [class*="plan"], [class*="tier"]')

            for i, price in enumerate(sorted(set(prices))[:4]):  # Max 4 plans
                plan_name = f"Plan {i+1}"

                # Try to categorize based on price position
                if i == 0:
                    tier_guess = "basic"
                elif i == len(prices) - 1 or i >= 3:
                    tier_guess = "enterprise"
                else:
                    tier_guess = "pro"

                plans.append({
                    "name": plan_name,
                    "price_monthly": price,
                    "price_yearly": None,
                    "tier": tier_guess
                })

            return plans

        except Exception:
            return []

    def _manual_competitor_entry(self, competitor_name: str, custom_url: Optional[str]) -> Dict:
        """Manual entry for competitor data"""
        # Get pricing plans
        plans = []
        add_plan = True

        while add_plan:
            plan_name = click.prompt(f"      Nom du plan", type=str, default="")
            if not plan_name:
                break

            price_monthly = click.prompt(f"      Prix mensuel (€)", type=float, default=0.0)

            has_yearly = click.confirm(f"      A un prix annuel ?", default=False)
            price_yearly = 0.0
            if has_yearly:
                price_yearly = click.prompt(f"      Prix annuel (€)", type=float, default=0.0)

            plans.append({
                "name": plan_name,
                "price_monthly": price_monthly,
                "price_yearly": price_yearly if price_yearly > 0 else None,
                "tier": categorize_plan_tier(plan_name)
            })

            add_plan = click.confirm(f"      Ajouter un autre plan ?", default=True)

        # Get pricing model
        click.echo("\n      Modèle de pricing:")
        click.echo("      1. Per user (par utilisateur)")
        click.echo("      2. Flat rate (forfaitaire)")
        click.echo("      3. Usage-based (à l'usage)")
        pricing_model_choice = click.prompt("      Choix", type=int, default=1)

        pricing_model_map = {1: "per_user", 2: "flat_rate", 3: "usage_based"}
        pricing_model = pricing_model_map.get(pricing_model_choice, "per_user")

        # Free trial
        has_trial = click.confirm("      Offre d'essai gratuit ?", default=True)
        trial_days = 14
        if has_trial:
            trial_days = click.prompt("      Durée (jours)", type=int, default=14)

        return {
            "name": competitor_name,
            "url": custom_url or f"https://{sanitize_competitor_name(competitor_name)}.com/pricing",
            "plans": plans,
            "pricing_model": pricing_model,
            "has_free_trial": has_trial,
            "trial_duration_days": trial_days if has_trial else 0,
            "scraped_at": datetime.now().isoformat()
        }

    def _analyze_market(self) -> Dict:
        """Analyze collected competitor data to extract market insights"""
        if not self.data["competitors"]:
            return {}

        # Collect prices by tier
        prices_by_tier = {
            "basic": [],
            "pro": [],
            "enterprise": []
        }

        pricing_models = {}
        has_freemium = 0
        has_free_trial = 0
        total_competitors = len(self.data["competitors"])

        for comp in self.data["competitors"]:
            # Pricing model distribution
            model = comp.get("pricing_model", "unknown")
            pricing_models[model] = pricing_models.get(model, 0) + 1

            # Free trial stats
            if comp.get("has_free_trial"):
                has_free_trial += 1

            # Prices by tier
            for plan in comp.get("plans", []):
                tier = plan.get("tier", "pro")
                price = plan.get("price_monthly", 0)
                if price > 0:
                    prices_by_tier[tier].append(price)
                elif plan.get("name", "").lower() in ["free", "gratuit"]:
                    has_freemium += 1

        # Calculate statistics
        analysis = {
            "average_price_basic": calculate_average(prices_by_tier["basic"]) if prices_by_tier["basic"] else 0,
            "average_price_pro": calculate_average(prices_by_tier["pro"]) if prices_by_tier["pro"] else 0,
            "average_price_enterprise": calculate_average(prices_by_tier["enterprise"]) if prices_by_tier["enterprise"] else 0,
            "median_price_pro": calculate_median(prices_by_tier["pro"]) if prices_by_tier["pro"] else 0,
            "min_price": min([p for prices in prices_by_tier.values() for p in prices]) if any(prices_by_tier.values()) else 0,
            "max_price": max([p for prices in prices_by_tier.values() for p in prices]) if any(prices_by_tier.values()) else 0,
            "freemium_percentage": (has_freemium / total_competitors * 100) if total_competitors > 0 else 0,
            "free_trial_percentage": (has_free_trial / total_competitors * 100) if total_competitors > 0 else 0,
            "pricing_strategies": {
                model: (count / total_competitors * 100)
                for model, count in pricing_models.items()
            }
        }

        return analysis

    def _display_summary(self):
        """Display summary of analysis"""
        analysis = self.data["market_analysis"]
        n_competitors = len(self.data["competitors"])

        click.echo("\n" + "="*50)
        click.echo("✓ Agent 1 terminé")
        click.echo("="*50)
        click.echo(f"📊 {n_competitors} concurrents analysés")

        if analysis:
            avg_pro = analysis.get("average_price_pro", 0)
            if avg_pro > 0:
                click.echo(f"💰 Prix moyen détecté : {avg_pro:.0f}€/mois (plan Pro)")

            pricing_strategies = analysis.get("pricing_strategies", {})
            if pricing_strategies:
                top_strategy = max(pricing_strategies.items(), key=lambda x: x[1])
                click.echo(f"📈 {top_strategy[1]:.0f}% utilisent un pricing {top_strategy[0]}")

            free_trial_pct = analysis.get("free_trial_percentage", 0)
            if free_trial_pct > 0:
                click.echo(f"🎁 {free_trial_pct:.0f}% offrent un essai gratuit")

        click.echo("\n→ Données sauvegardées dans pricing_data.json")
        click.echo("→ Prêt à lancer l'Agent 2")


def main():
    """Test the agent standalone"""
    agent = CompetitiveAgent()
    agent.run()


if __name__ == "__main__":
    main()
