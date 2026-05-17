"""Main CLI entry point for VoiceFlow.

Provides commands for initializing, validating, simulating, serving,
testing voice agents, and listing available models.
Uses argparse and rich for beautiful terminal UI.
"""

import argparse
import asyncio
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table
from rich.text import Text
from rich import box

from voiceflow import __version__
from voiceflow.config import VoiceFlowConfig
from voiceflow.flow import FlowParser, FlowValidationError
from voiceflow.plugins.loader import PluginLoader

console = Console()

BASIC_AGENT_TEMPLATE = """name: Basic Agent
version: "1.0"
description: A simple voice AI agent

settings:
  llm:
    provider: openai
    model: gpt-4o-mini
    api_key: ${{OPENAI_API_KEY}}
    base_url: https://api.openai.com/v1
  tts:
    provider: edge
    voice: zh-CN-XiaoxiaoNeural
  stt:
    provider: openai
    model: whisper-1
  max_duration: 300
  language: zh-CN

flow:
  - id: greeting
    type: greeting
    message: "你好！我是智能助手，请问有什么可以帮您？"
    next: await_input

  - id: await_input
    type: collect_input
    timeout: 10
    no_input_message: "请问您还在吗？"
    no_input_retries: 3
    next: process_intent

  - id: process_intent
    type: intent
    intents:
      - name: greeting
        patterns: ["你好", "嗨", "hello"]
        next: greeting
      - name: farewell
        patterns: ["再见", "拜拜", "bye"]
        next: goodbye
      - name: default
        next: ai_response

  - id: ai_response
    type: response
    llm_prompt: "你是一个友好的AI助手。用户说：{user_input}。请简洁回复。"
    next: await_input

  - id: goodbye
    type: hangup
    message: "感谢您的来电，再见！"
"""


def cmd_init(args: argparse.Namespace) -> int:
    """Initialize a new VoiceFlow agent project.

    Args:
        args: Parsed command-line arguments.

    Returns:
        Exit code (0 for success, 1 for error).
    """
    target_dir = Path(args.directory)
    flow_file = target_dir / "agent.yaml"

    if target_dir.exists() and any(target_dir.iterdir()):
        console.print(
            f"[yellow]Warning:[/yellow] Directory '{target_dir}' already exists and is not empty."
        )
        if not args.force:
            console.print("Use --force to overwrite existing files.")
            return 1

    target_dir.mkdir(parents=True, exist_ok=True)

    with console.status("[bold green]Creating agent project..."):
        flow_file.write_text(BASIC_AGENT_TEMPLATE, encoding="utf-8")

    console.print()
    console.print(
        Panel(
            f"[bold green]Agent project created successfully![/bold green]\n\n"
            f"  Directory: {target_dir.resolve()}\n"
            f"  Flow file: {flow_file.resolve()}\n\n"
            f"Next steps:\n"
            f"  1. Edit {flow_file.name} to customize your agent\n"
            f"  2. Run [cyan]voiceflow validate {flow_file.name}[/cyan] to check\n"
            f"  3. Run [cyan]voiceflow simulate {flow_file.name}[/cyan] to test",
            title="VoiceFlow Init",
            border_style="green",
        )
    )
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    """Validate a YAML flow definition file.

    Args:
        args: Parsed command-line arguments.

    Returns:
        Exit code (0 for success, 1 for error).
    """
    flow_path = Path(args.flow_file)
    if not flow_path.exists():
        console.print(f"[red]Error:[/red] Flow file not found: {flow_path}")
        return 1

    console.print(f"[bold]Validating:[/bold] {flow_path}")
    console.print()

    parser = FlowParser()
    try:
        definition = parser.parse_file(flow_path)
    except FlowValidationError as e:
        console.print(f"[red]Validation failed:[/red]\n{e}")
        return 1

    # Show basic info
    info_table = Table(title="Flow Information", box=box.ROUNDED)
    info_table.add_column("Property", style="cyan")
    info_table.add_column("Value", style="white")
    info_table.add_row("Name", definition.name)
    info_table.add_row("Version", definition.version)
    info_table.add_row("Description", definition.description or "(none)")
    info_table.add_row("Nodes", str(len(definition.flow)))
    info_table.add_row("Language", definition.settings.language)
    info_table.add_row("Max Duration", f"{definition.settings.max_duration}s")
    console.print(info_table)
    console.print()

    # Show node list
    node_table = Table(title="Flow Nodes", box=box.ROUNDED)
    node_table.add_column("ID", style="cyan")
    node_table.add_column("Type", style="green")
    node_table.add_column("Next", style="yellow")
    node_table.add_column("Details", style="white")

    for node in definition.flow:
        details = ""
        if node.message:
            details = node.message[:50] + ("..." if len(node.message) > 50 else "")
        elif node.llm_prompt:
            details = node.llm_prompt[:50] + ("..." if len(node.llm_prompt) > 50 else "")
        elif node.intents:
            intent_names = ", ".join(i.name for i in node.intents)
            details = f"intents: {intent_names}"
        elif node.transfer_to:
            details = f"transfer to: {node.transfer_to}"

        node_table.add_row(
            node.id,
            node.type,
            node.next or "(terminal)",
            details,
        )

    console.print(node_table)
    console.print()

    # Run additional validation
    is_valid, errors = parser.validate()
    if is_valid:
        console.print("[bold green]Validation passed![/bold green] No issues found.")
        return 0
    else:
        console.print("[bold yellow]Validation warnings:[/bold yellow]")
        for error in errors:
            console.print(f"  [yellow]-[/yellow] {error}")
        return 0


def cmd_simulate(args: argparse.Namespace) -> int:
    """Run the interactive conversation simulator.

    Args:
        args: Parsed command-line arguments.

    Returns:
        Exit code.
    """
    flow_path = Path(args.flow_file)
    if not flow_path.exists():
        console.print(f"[red]Error:[/red] Flow file not found: {flow_path}")
        return 1

    parser = FlowParser()
    try:
        definition = parser.parse_file(flow_path)
    except FlowValidationError as e:
        console.print(f"[red]Flow validation failed:[/red]\n{e}")
        return 1

    # Create LLM adapter
    llm_settings = definition.settings.llm
    provider = llm_settings.get("provider", "openai")
    model = llm_settings.get("model", "gpt-4o-mini")
    api_key = llm_settings.get("api_key", "")
    base_url = llm_settings.get("base_url")

    # Check for mock mode
    if args.mock:
        from voiceflow.simulator import MockLLM
        llm = MockLLM(model="mock")
        console.print("[yellow]Running in mock mode (no real API calls)[/yellow]\n")
    else:
        try:
            llm = PluginLoader.create_llm(
                provider=provider,
                model=model,
                api_key=api_key if api_key and not api_key.startswith("${") else None,
                base_url=base_url,
            )
        except ValueError as e:
            console.print(f"[red]Error creating LLM:[/red] {e}")
            return 1

    # Create engine and simulator
    from voiceflow.engine import ConversationEngine
    from voiceflow.simulator import Simulator

    engine = ConversationEngine(
        flow_definition=definition,
        llm=llm,
        max_duration=definition.settings.max_duration,
    )
    simulator = Simulator(engine)

    console.print(
        Panel(
            f"[bold]VoiceFlow Simulator[/bold]\n"
            f"Agent: {definition.name} (v{definition.version})\n"
            f"LLM: {provider}/{model}\n"
            f"Type [cyan]quit[/cyan] to exit, [cyan]vars[/cyan] to show variables, "
            f"[cyan]state[/cyan] to show state",
            title="Simulator",
            border_style="blue",
        )
    )
    console.print()

    # Start the conversation
    async def _run_simulator() -> None:
        messages = await simulator.start()
        for msg in messages:
            console.print(f"[bold green]Agent:[/bold green] {msg.text}")

        console.print()
        console.print("[cyan]You:[/cyan] ", end="")

        loop = asyncio.get_event_loop()

        while True:
            try:
                user_input = await loop.run_in_executor(None, input)
            except (EOFError, KeyboardInterrupt):
                console.print("\n[yellow]Exiting simulator.[/yellow]")
                break

            user_input = user_input.strip()

            if not user_input:
                continue

            if user_input.lower() in ("quit", "exit", "q"):
                console.print("[yellow]Exiting simulator.[/yellow]")
                break

            if user_input.lower() == "vars":
                variables = simulator.get_variables()
                if variables:
                    var_table = Table(title="Variables", box=box.SIMPLE)
                    var_table.add_column("Key", style="cyan")
                    var_table.add_column("Value", style="white")
                    for k, v in variables.items():
                        var_table.add_row(k, str(v))
                    console.print(var_table)
                else:
                    console.print("[dim]No variables set.[/dim]")
                console.print("[cyan]You:[/cyan] ", end="")
                continue

            if user_input.lower() == "state":
                state = simulator.get_state()
                node = simulator.get_active_node()
                console.print(f"  State: [yellow]{state}[/yellow]")
                console.print(f"  Node:  [cyan]{node}[/cyan]")
                console.print("[cyan]You:[/cyan] ", end="")
                continue

            if user_input.lower() == "help":
                console.print(
                    "  [cyan]quit/exit[/cyan] - Exit simulator\n"
                    "  [cyan]vars[/cyan]      - Show current variables\n"
                    "  [cyan]state[/cyan]     - Show current state and node\n"
                    "  [cyan]help[/cyan]      - Show this help\n"
                    "  [cyan]hangup[/cyan]    - Simulate a hangup\n"
                    "  [cyan]timeout[/cyan]   - Simulate a timeout (no input)"
                )
                console.print("[cyan]You:[/cyan] ", end="")
                continue

            if user_input.lower() == "hangup":
                messages = await simulator.send_hangup()
                for msg in messages:
                    console.print(f"[bold red]System:[/bold red] {msg.text}")
                break

            if user_input.lower() == "timeout":
                messages = await simulator.send_timeout()
                for msg in messages:
                    console.print(f"[bold yellow]System:[/bold yellow] {msg.text}")
                console.print("[cyan]You:[/cyan] ", end="")
                continue

            # Send message to engine
            with console.status("[bold green]Thinking..."):
                messages = await simulator.send_message(user_input)

            console.print()
            for msg in messages:
                console.print(f"[bold green]Agent:[/bold green] {msg.text}")

            # Check if conversation ended
            state = simulator.get_state()
            if state and state.value == "hangup":
                console.print("[yellow]Conversation ended.[/yellow]")
                break

            console.print()
            console.print("[cyan]You:[/cyan] ", end="")

    asyncio.run(_run_simulator())
    return 0


def cmd_serve(args: argparse.Namespace) -> int:
    """Start the webhook server for phone/webhook channels.

    Args:
        args: Parsed command-line arguments.

    Returns:
        Exit code.
    """
    flow_path = Path(args.flow_file)
    if not flow_path.exists():
        console.print(f"[red]Error:[/red] Flow file not found: {flow_path}")
        return 1

    parser = FlowParser()
    try:
        definition = parser.parse_file(flow_path)
    except FlowValidationError as e:
        console.print(f"[red]Flow validation failed:[/red]\n{e}")
        return 1

    channel_name = args.channel
    port = args.port

    console.print(
        Panel(
            f"[bold]VoiceFlow Server[/bold]\n"
            f"Agent: {definition.name}\n"
            f"Channel: {channel_name}\n"
            f"Port: {port}\n\n"
            f"[yellow]Note:[/yellow] Full HTTP server implementation requires\n"
            f"additional dependencies. Use this as a starting point for\n"
            f"your production deployment.",
            title="Server Mode",
            border_style="blue",
        )
    )

    try:
        channel = PluginLoader.create_channel(
            name=channel_name,
            config={"port": port},
        )
        console.print(f"[green]Channel '{channel_name}' created successfully.[/green]")
    except ValueError as e:
        console.print(f"[red]Error:[/red] {e}")
        return 1

    async def _run_server() -> None:
        await channel.connect()
        console.print(f"[green]Server started on port {port}[/green]")
        console.print("Press Ctrl+C to stop.")

        try:
            while True:
                await asyncio.sleep(1)
        except asyncio.CancelledError:
            pass
        finally:
            await channel.disconnect()
            console.print("[yellow]Server stopped.[/yellow]")

    try:
        asyncio.run(_run_server())
    except KeyboardInterrupt:
        console.print("\n[yellow]Shutting down server...[/yellow]")

    return 0


def cmd_test(args: argparse.Namespace) -> int:
    """Run automated conversation tests.

    Args:
        args: Parsed command-line arguments.

    Returns:
        Exit code (0 for all passed, 1 for failures).
    """
    flow_path = Path(args.flow_file)
    if not flow_path.exists():
        console.print(f"[red]Error:[/red] Flow file not found: {flow_path}")
        return 1

    parser = FlowParser()
    try:
        definition = parser.parse_file(flow_path)
    except FlowValidationError as e:
        console.print(f"[red]Flow validation failed:[/red]\n{e}")
        return 1

    from voiceflow.engine import ConversationEngine
    from voiceflow.simulator import MockLLM, Simulator, TestScript, TestStep

    # Create mock LLM
    mock_responses = {
        "天气": "今天天气晴朗，温度25度左右。",
        "帮助": "我可以帮您查询天气、回答问题等。",
    }
    llm = MockLLM(responses=mock_responses)

    engine = ConversationEngine(
        flow_definition=definition,
        llm=llm,
        max_duration=definition.settings.max_duration,
    )
    simulator = Simulator(engine)

    # Build test script
    steps = [
        TestStep(input_text="你好", expected_contains="你好"),
        TestStep(input_text="再见", expected_contains="再见"),
    ]

    script = TestScript(
        name=f"Auto-test for {definition.name}",
        description="Automated conversation flow test",
        steps=steps,
    )

    console.print(f"[bold]Running tests for:[/bold] {definition.name}")
    console.print()

    async def _run_tests() -> int:
        results = await simulator.run_test_script(script)

        result_table = Table(title="Test Results", box=box.ROUNDED)
        result_table.add_column("#", style="dim", width=4)
        result_table.add_column("Input", style="cyan", width=20)
        result_table.add_column("Status", width=8)
        result_table.add_column("Response", style="white")
        result_table.add_column("Time", style="dim", width=10)

        passed = 0
        failed = 0

        for r in results:
            status = "[bold green]PASS[/bold green]" if r.passed else "[bold red]FAIL[/bold red]"
            if r.passed:
                passed += 1
            else:
                failed += 1

            response_preview = r.response[:60] + ("..." if len(r.response) > 60 else "")
            result_table.add_row(
                str(r.step_index + 1),
                r.input_text,
                status,
                response_preview,
                f"{r.duration_ms:.0f}ms",
            )

        console.print(result_table)
        console.print()

        if failed > 0:
            console.print("[bold red]Failures:[/bold red]")
            for r in results:
                if not r.passed:
                    console.print(f"  Step {r.step_index + 1}: {r.error_message}")
            console.print()

        console.print(
            f"Results: [bold green]{passed} passed[/bold green], "
            f"[bold red]{failed} failed[/bold red], "
            f"{len(results)} total"
        )

        return 1 if failed > 0 else 0

    return asyncio.run(_run_tests())


def cmd_list_models(args: argparse.Namespace) -> int:
    """List available LLM, TTS, and STT models.

    Args:
        args: Parsed command-line arguments.

    Returns:
        Exit code.
    """
    registry = PluginLoader.get_registry()

    # LLM Models
    console.print()
    console.print("[bold]LLM Providers & Models[/bold]")
    llm_table = Table(box=box.ROUNDED)
    llm_table.add_column("Provider", style="cyan", width=12)
    llm_table.add_column("Models", style="white")

    for provider_name in registry.list_llm_providers():
        llm_cls = registry.get_llm(provider_name)
        if llm_cls:
            instance = llm_cls.__new__(llm_cls)
            models = instance.list_models()
            llm_table.add_row(provider_name, ", ".join(models))

    console.print(llm_table)

    # TTS Providers
    console.print()
    console.print("[bold]TTS Providers & Voices[/bold]")
    tts_table = Table(box=box.ROUNDED)
    tts_table.add_column("Provider", style="cyan", width=12)
    tts_table.add_column("Voices", style="white")

    for provider_name in registry.list_tts_providers():
        tts_cls = registry.get_tts(provider_name)
        if tts_cls:
            instance = tts_cls.__new__(tts_cls)
            voices = instance.list_voices()
            voice_strs = [f"{v['id']} ({v['name']})" for v in voices]
            tts_table.add_row(provider_name, "\n".join(voice_strs))

    console.print(tts_table)

    # STT Providers
    console.print()
    console.print("[bold]STT Providers[/bold]")
    stt_table = Table(box=box.ROUNDED)
    stt_table.add_column("Provider", style="cyan", width=12)
    stt_table.add_column("Info", style="white")

    for provider_name in registry.list_stt_providers():
        stt_cls = registry.get_stt(provider_name)
        if stt_cls:
            stt_table.add_row(provider_name, "Speech-to-Text support")

    console.print(stt_table)

    # Channel Providers
    console.print()
    console.print("[bold]Channel Adapters[/bold]")
    ch_table = Table(box=box.ROUNDED)
    ch_table.add_column("Channel", style="cyan", width=12)
    ch_table.add_column("Description", style="white")

    channel_descriptions = {
        "cli": "Terminal/CLI for local testing",
        "phone": "Phone (Twilio compatible)",
        "webhook": "Generic webhook for custom integrations",
    }
    for channel_name in registry.list_channel_providers():
        desc = channel_descriptions.get(channel_name, "Custom channel adapter")
        ch_table.add_row(channel_name, desc)

    console.print(ch_table)
    console.print()

    return 0


def cmd_config(args: argparse.Namespace) -> int:
    """Manage VoiceFlow configuration.

    Args:
        args: Parsed command-line arguments.

    Returns:
        Exit code.
    """
    if args.action == "init":
        config = VoiceFlowConfig()
        config.init_default()
        console.print(
            f"[green]Default configuration created at:[/green] {config.config_path}"
        )
        return 0

    elif args.action == "show":
        config = VoiceFlowConfig()
        if not config.raw:
            console.print(
                "[yellow]No configuration found.[/yellow] "
                f"Run [cyan]voiceflow config init[/cyan] to create one at {config.config_path}"
            )
            return 0
        console.print(
            Panel(
                config.display_config(),
                title=f"Configuration ({config.config_path})",
                border_style="blue",
            )
        )
        return 0

    elif args.action == "set":
        if not args.key or not args.value:
            console.print("[red]Error:[/red] --key and --value are required for 'set' action.")
            return 1
        config = VoiceFlowConfig()
        config.set(args.key, args.value)
        config.save()
        console.print(f"[green]Set {args.key} = {args.value}[/green]")
        return 0

    else:
        console.print(f"[red]Unknown config action:[/red] {args.action}")
        return 1


def build_parser() -> argparse.ArgumentParser:
    """Build the argument parser for the VoiceFlow CLI.

    Returns:
        Configured ArgumentParser instance.
    """
    parser = argparse.ArgumentParser(
        prog="voiceflow",
        description="VoiceFlow - A lightweight Voice AI Agent building engine",
    )
    parser.add_argument(
        "-V", "--version",
        action="version",
        version=f"VoiceFlow v{__version__}",
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # init command
    init_parser = subparsers.add_parser("init", help="Initialize a new agent project")
    init_parser.add_argument(
        "directory",
        nargs="?",
        default=".",
        help="Directory to create the project in (default: current directory)",
    )
    init_parser.add_argument(
        "--force", "-f",
        action="store_true",
        help="Overwrite existing files",
    )

    # validate command
    validate_parser = subparsers.add_parser("validate", help="Validate a YAML flow definition")
    validate_parser.add_argument(
        "flow_file",
        help="Path to the YAML flow definition file",
    )

    # simulate command
    sim_parser = subparsers.add_parser("simulate", help="Run conversation simulator")
    sim_parser.add_argument(
        "flow_file",
        help="Path to the YAML flow definition file",
    )
    sim_parser.add_argument(
        "--mock", "-m",
        action="store_true",
        help="Use mock LLM (no API calls)",
    )

    # serve command
    serve_parser = subparsers.add_parser("serve", help="Start webhook server")
    serve_parser.add_argument(
        "flow_file",
        help="Path to the YAML flow definition file",
    )
    serve_parser.add_argument(
        "--channel", "-c",
        default="webhook",
        choices=["webhook", "phone", "cli"],
        help="Channel type (default: webhook)",
    )
    serve_parser.add_argument(
        "--port", "-p",
        type=int,
        default=8080,
        help="Server port (default: 8080)",
    )

    # test command
    test_parser = subparsers.add_parser("test", help="Run automated conversation tests")
    test_parser.add_argument(
        "flow_file",
        help="Path to the YAML flow definition file",
    )

    # list-models command
    subparsers.add_parser("list-models", help="List available LLM/TTS/STT models")

    # config command
    config_parser = subparsers.add_parser("config", help="Manage configuration")
    config_parser.add_argument(
        "action",
        choices=["init", "show", "set"],
        help="Config action: init (create default), show (display), set (update a value)",
    )
    config_parser.add_argument("--key", help="Configuration key (for 'set' action)")
    config_parser.add_argument("--value", help="Configuration value (for 'set' action)")

    return parser


def main() -> int:
    """Main CLI entry point.

    Returns:
        Exit code.
    """
    parser = build_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 0

    command_map = {
        "init": cmd_init,
        "validate": cmd_validate,
        "simulate": cmd_simulate,
        "serve": cmd_serve,
        "test": cmd_test,
        "list-models": cmd_list_models,
        "config": cmd_config,
    }

    handler = command_map.get(args.command)
    if handler:
        try:
            return handler(args)
        except KeyboardInterrupt:
            console.print("\n[yellow]Interrupted.[/yellow]")
            return 130
        except Exception as e:
            console.print(f"[red]Unexpected error:[/red] {e}")
            return 1
    else:
        parser.print_help()
        return 1


if __name__ == "__main__":
    sys.exit(main())
