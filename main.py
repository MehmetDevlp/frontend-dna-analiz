import asyncio
import click
from rich.console import Console
from core.crawler.engine import BrowserEngine
from core.extractor.dom_analyzer import DOMAnalyzer
from core.analyzer.design_tokens import DesignTokenExtractor
from core.ai.factory import AIFactory
from core.exporter.json_builder import JSONExporter
from core.utils.logger import logger

console = Console()

@click.group()
def cli():
    """AI-supported frontend reverse engineering and reconstruction engine."""
    pass

@cli.command()
@click.argument('url')
@click.option('--format', default='json', help='Export format (json, etc.)')
@click.option('--ai-provider', default='gemini', help='AI Provider (gemini, qwen, deepseek, openrouter, ollama, mock)')
def analyze(url, format, ai_provider):
    """Analyze a website and extract its frontend DNA."""
    console.print(f"[bold green]Starting analysis for: {url} using {ai_provider}[/bold green]")
    asyncio.run(run_analysis(url, format, ai_provider))

@cli.command()
@click.argument('site1')
@click.argument('site2')
def compare(site1, site2):
    """Compare two websites and generate similarity score."""
    console.print(f"[bold yellow]Comparing {site1} and {site2}...[/bold yellow]")
    pass

@cli.command()
@click.argument('url')
@click.option('--format', default='json', help='Export format')
def export(url, format):
    """Export frontend DNA data."""
    console.print(f"[bold blue]Exporting {url} as {format}...[/bold blue]")
    pass

async def run_analysis(url: str, output_format: str, ai_provider_name: str):
    try:
        browser_engine = BrowserEngine()
        
        logger.info(f"Navigating to {url} and capturing DOM state...")
        page_state = await browser_engine.capture_state(url)
        
        logger.info("Extracting CSS and DOM tree...")
        dom_analyzer = DOMAnalyzer(page_state)
        raw_data = await dom_analyzer.extract()
        
        logger.info("Extracting design tokens...")
        token_extractor = DesignTokenExtractor(raw_data)
        design_system = token_extractor.extract_tokens()
        
        logger.info(f"Running AI Component Classification via {ai_provider_name}...")
        ai_provider = AIFactory.create(ai_provider_name)
        components = await ai_provider.classify_components(raw_data)
        
        logger.info("Building Export Payload...")
        exporter = JSONExporter()
        await exporter.export(url, design_system, components)
        
        console.print("[bold green]Analysis successfully completed![/bold green]")
    except Exception as e:
        logger.error(f"Analysis failed: {e}")

if __name__ == '__main__':
    cli()
