"""
NOSIKE Logger — Beautiful console output
"""

from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from datetime import datetime

console = Console()

BANNER = """
███╗   ██╗ ██████╗ ███████╗██╗██╗  ██╗███████╗
████╗  ██║██╔═══██╗██╔════╝██║██║ ██╔╝██╔════╝
██╔██╗ ██║██║   ██║███████╗██║█████╔╝ █████╗
██║╚██╗██║██║   ██║╚════██║██║██╔═██╗ ██╔══╝
██║ ╚████║╚██████╔╝███████║██║██║  ██╗███████╗
╚═╝  ╚═══╝ ╚═════╝ ╚══════╝╚═╝╚═╝  ╚═╝╚══════╝
"""

def show_banner():
    console.print(Panel(
        Text(BANNER, style="bold magenta", justify="center"),
        subtitle="⚡ Your silent content machine",
        border_style="magenta"
    ))

def info(msg):
    timestamp = datetime.now().strftime("%H:%M:%S")
    console.print(f"[dim]{timestamp}[/dim] [cyan]ℹ[/cyan]  {msg}")

def success(msg):
    timestamp = datetime.now().strftime("%H:%M:%S")
    console.print(f"[dim]{timestamp}[/dim] [green]✅[/green] {msg}")

def warning(msg):
    timestamp = datetime.now().strftime("%H:%M:%S")
    console.print(f"[dim]{timestamp}[/dim] [yellow]⚠️[/yellow]  {msg}")

def error(msg):
    timestamp = datetime.now().strftime("%H:%M:%S")
    console.print(f"[dim]{timestamp}[/dim] [red]❌[/red] {msg}")

def step(number, total, msg):
    timestamp = datetime.now().strftime("%H:%M:%S")
    console.print(f"[dim]{timestamp}[/dim] [magenta][{number}/{total}][/magenta] {msg}")

def money(msg):
    timestamp = datetime.now().strftime("%H:%M:%S")
    console.print(f"[dim]{timestamp}[/dim] [green]💰[/green] {msg}")

def video_complete(video_num, total):
    console.print(Panel(
        f"🎬 Video {video_num}/{total} COMPLETE — Ready to post!",
        border_style="green"
    ))
