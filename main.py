# main.py

import click
import sys
from pathlib import Path

# Add current directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from shared.data_store import DataStore


# Agent imports (will be created)
try:
    from agents.agent_1_competitive import CompetitiveAgent
    from agents.agent_2_targeting import TargetingAgent
    from agents.agent_3_costs import CostAnalysisAgent
    from agents.agent_4_modeling import FinancialModelingAgent
    from agents.agent_5_optimization import OptimizationAgent
    from agents.agent_6_testing import TestingAgent
    from agents.agent_7_presentation import PresentationAgent
except ImportError as e:
    # Agents not yet created, will use placeholders
    CompetitiveAgent = None
    TargetingAgent = None
    CostAnalysisAgent = None
    FinancialModelingAgent = None
    OptimizationAgent = None
    TestingAgent = None
    PresentationAgent = None


AGENTS = {
    1: ("Competitive Intelligence", CompetitiveAgent),
    2: ("Target Audience & Value Proposition", TargetingAgent),
    3: ("Cost Analysis", CostAnalysisAgent),
    4: ("Financial Modeling", FinancialModelingAgent),
    5: ("Pricing Optimization", OptimizationAgent),
    6: ("A/B Testing & Validation", TestingAgent),
    7: ("Presentation & Dashboard", PresentationAgent)
}


@click.group()
@click.version_option(version="1.0.0")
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

        agent_name, agent_class = AGENTS[agent_num]

        if agent_class is None:
            click.echo(f"\n⚠️  Agent {agent_num} ({agent_name}) n'est pas encore implémenté")
            click.echo("Veuillez créer les fichiers agent correspondants.")
            return

        click.echo(f"\n{'='*50}")
        click.echo(f"Starting Agent {agent_num}/7: {agent_name}")
        click.echo(f"{'='*50}\n")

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
        except Exception as e:
            click.echo(f"\n❌ Erreur: {str(e)}")
            if click.confirm("Voulez-vous continuer malgré l'erreur ?"):
                continue
            else:
                return

    click.echo("\n" + "="*50)
    click.echo("🎉 ANALYSE TERMINÉE !")
    click.echo("="*50)
    click.echo("\n📊 Votre stratégie de pricing complète est disponible dans:")
    click.echo("   - output/pricing_dashboard.html (ouvrir dans navigateur)")
    click.echo("   - output/pricing_strategy_report.pdf")
    click.echo("   - pricing_data.json (données brutes)")


@cli.command()
@click.argument('agent_number', type=click.IntRange(1, 7))
def run_agent(agent_number):
    """Run a specific agent by number (1-7)"""
    store = DataStore()

    agent_name, agent_class = AGENTS[agent_number]

    if agent_class is None:
        click.echo(f"⚠️  Agent {agent_number} ({agent_name}) n'est pas encore implémenté")
        return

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
                _, required_agent_class = AGENTS[agent_num]
                if required_agent_class:
                    agent = required_agent_class()
                    agent.run()

    # Run requested agent
    click.echo(f"\n🚀 Lancement de l'Agent {agent_number}: {agent_name}\n")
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
            if PresentationAgent:
                agent = PresentationAgent()
                agent.run()
        return

    click.echo(f"Reprise à l'Agent {next_agent}/7...\n")

    for agent_num in range(next_agent, 8):
        agent_name, agent_class = AGENTS[agent_num]

        if agent_class is None:
            click.echo(f"⚠️  Agent {agent_num} ({agent_name}) n'est pas implémenté")
            return

        click.echo(f"\n{'='*50}")
        click.echo(f"Agent {agent_num}/7: {agent_name}")
        click.echo(f"{'='*50}\n")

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
        status_icon = "✓" if i in completed else "○"
        agent_name, _ = AGENTS[i]
        click.echo(f"{status_icon} Agent {i}: {agent_name}")

    click.echo("\n" + "="*50)
    click.echo(f"Progression: {len(completed)}/7 agents complétés ({int(len(completed)/7*100)}%)")

    if len(completed) < 7:
        click.echo(f"\nProchain agent: {len(completed) + 1}")
        click.echo("Lancez 'python main.py resume' pour continuer")
    else:
        click.echo("\n✓ Analyse complète!")


@cli.command()
@click.option('--format', type=click.Choice(['html', 'pdf', 'json', 'csv', 'all']), default='all')
def export(format):
    """Export results in specified format"""
    store = DataStore()

    if not store.is_agent_complete(7):
        click.echo("⚠️  L'Agent 7 (Présentation) doit être complété avant l'export")
        if click.confirm("Voulez-vous lancer l'Agent 7 maintenant ?"):
            if PresentationAgent:
                agent = PresentationAgent()
                agent.run()
        return

    formats_to_export = [format] if format != 'all' else ['html', 'pdf', 'json', 'csv']

    for fmt in formats_to_export:
        click.echo(f"Exportation {fmt.upper()}...", nl=False)
        try:
            if fmt == 'html':
                if PresentationAgent:
                    agent = PresentationAgent()
                    agent.generate_html_dashboard()
            elif fmt == 'pdf':
                if PresentationAgent:
                    agent = PresentationAgent()
                    agent.generate_pdf_report()
            elif fmt == 'json':
                store.export_json('output/pricing_data_export.json')
            elif fmt == 'csv':
                store.export_csv('output/pricing_tables.csv')

            click.echo(" ✓")
        except Exception as e:
            click.echo(f" ❌ Erreur: {str(e)}")


@cli.command()
def reset():
    """Reset all data and start fresh"""
    if click.confirm("⚠️  Cela va supprimer toutes les données. Continuer ?", abort=True):
        store = DataStore()
        store.data = store._init_structure()
        store.save()
        click.echo("✓ Données réinitialisées")
        click.echo("Lancez 'python main.py start' pour recommencer")


@cli.command()
def info():
    """Show information about the project"""
    click.echo("\n╔════════════════════════════════════════════╗")
    click.echo("║  Pricing Strategy AI Assistant             ║")
    click.echo("║  Version 1.0.0                             ║")
    click.echo("╚════════════════════════════════════════════╝\n")

    click.echo("📚 Description:")
    click.echo("   Un système de 7 agents IA séquentiels pour optimiser")
    click.echo("   le pricing de votre produit SaaS.\n")

    click.echo("🤖 Agents disponibles:")
    for num, (name, _) in AGENTS.items():
        click.echo(f"   {num}. {name}")

    click.echo("\n💡 Commandes principales:")
    click.echo("   python main.py start    - Lancer l'analyse complète")
    click.echo("   python main.py resume   - Reprendre où vous étiez")
    click.echo("   python main.py status   - Voir la progression")
    click.echo("   python main.py reset    - Recommencer à zéro")

    click.echo("\n📖 Documentation: Voir README.md")
    click.echo()


if __name__ == '__main__':
    cli()
