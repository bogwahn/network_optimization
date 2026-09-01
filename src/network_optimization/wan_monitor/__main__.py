"""CLI entry point for WAN monitor."""

from __future__ import annotations

import argparse
import sys

from .config_loader import load_config
from .controller import WanMonitorController
from .domain import LedSnapshot
from .report_generator import generate_spectrum_report, load_incidents, should_generate_report
from .reporters import CompositeReporter, JsonLogReporter, StdoutReporter


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Monitor Spectrum WAN connectivity and classify incidents")
    parser.add_argument(
        "--mode",
        choices=["once", "watch", "incident", "report"],
        default="watch",
        help="Run mode (default: watch)",
    )
    parser.add_argument("--config", help="Path to wan_monitor.yaml or wan_monitor.json")
    parser.add_argument("--led", nargs="*", default=[], help="Reported LED identifiers (e.g. ont_los gateway_internet)")
    parser.add_argument("--note", help="Optional note for manual incident capture")
    parser.add_argument("--stdout", action="store_true", help="Also print human-readable output")
    parser.add_argument("--verbose", action="store_true", help="Verbose logging")
    parser.add_argument("--min-incidents", type=int, default=3, help="Minimum incidents before report generation")
    parser.add_argument(
        "--force-report",
        action="store_true",
        help="Generate Spectrum report even if threshold not met",
    )
    return parser


def create_reporter(config, stdout: bool) -> CompositeReporter | JsonLogReporter | StdoutReporter:
    reporters = [
        JsonLogReporter(
            log_file=config.watch.log_file,
            incident_log_file=config.watch.incident_log_file,
        )
    ]
    if stdout:
        reporters.append(StdoutReporter())
    if len(reporters) == 1:
        return reporters[0]
    return CompositeReporter(reporters)


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    config = load_config(args.config)
    if args.verbose:
        config.watch.verbose = True

    reporter = create_reporter(config, stdout=args.stdout or args.mode != "watch")
    controller = WanMonitorController(config=config, reporter=reporter)

    if args.mode == "once":
        controller.run_once()
        return 0

    if args.mode == "watch":
        controller.run_watch()
        return 0

    if args.mode == "incident":
        led_snapshot = LedSnapshot(reported_leds=list(args.led or []), note=args.note)
        bundle = controller.handle_incident(trigger="manual", led_snapshot=led_snapshot)
        if args.stdout and bundle.classification:
            print(bundle.classification.recommended_action)
        return 0

    incidents = load_incidents(config.watch.incident_log_file)
    if not incidents and not args.force_report:
        print("No incidents found. Run watch mode or trigger --mode incident first.", file=sys.stderr)
        return 1

    if not should_generate_report(incidents, min_incidents=args.min_incidents) and not args.force_report:
        print(
            f"Only {len(incidents)} incident(s) logged; need {args.min_incidents} or ONT LOS evidence.",
            file=sys.stderr,
        )
        return 1

    report_path = generate_spectrum_report(incidents, config.watch.report_dir)
    print(report_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
