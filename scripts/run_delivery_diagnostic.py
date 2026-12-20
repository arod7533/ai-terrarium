#!/usr/bin/env python3
"""Preview a qualified delivery experiment; paid calls require --execute explicitly."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from terrarium.delivery_live import qualification, run_batch
from terrarium.persistence import Store
from terrarium.providers.openrouter import OpenRouterProvider, client_for


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--api-key-file', type=Path, required=True)
    parser.add_argument('--model', required=True)
    parser.add_argument('--endpoint', required=True)
    parser.add_argument('--prompt-ceiling', required=True, help='USD per input token')
    parser.add_argument('--completion-ceiling', required=True, help='USD per output token')
    parser.add_argument('--mode', choices=('tools', 'structured'), default='tools')
    parser.add_argument('--db', type=Path, help='New dedicated SQLite path; existing files refused')
    parser.add_argument('--preview-file', type=Path, help='Save full qualified profile/request JSON here')
    parser.add_argument('--execute', action='store_true', help='Authorize up to 24 paid calls, $0.25 cap')
    args = parser.parse_args()
    if args.execute and (args.db is None or args.db.exists()):
        parser.error('--execute requires a fresh --db path')
    if args.preview_file and (args.preview_file.resolve() == args.api_key_file.resolve()
                              or (args.db and args.preview_file.resolve() == args.db.resolve())):
        parser.error('Preview file must differ from credentials and database')
    if args.preview_file and args.preview_file.exists():
        parser.error('Preview file already exists; choose a fresh path')
    if args.execute and args.db.with_suffix('.report.json').exists():
        parser.error('Report file already exists; choose a fresh database path')
    # Explicit file only; never print or discover secrets from environment/config.
    key = args.api_key_file.read_text().strip()
    if not key:
        parser.error('API key file is empty')
    with client_for(key) as client:
        provider = OpenRouterProvider.preflight(
            client, model=args.model, endpoint=args.endpoint, mode=args.mode,
            prompt_ceiling=args.prompt_ceiling, completion_ceiling=args.completion_ceiling,
            max_output_tokens=256, decision_limit=16, world_version='shared-v1',
            condition='delivery_diagnostic')
        preview = qualification(provider)
        if args.preview_file:
            with args.preview_file.open('x') as output:
                output.write(json.dumps({'profile': provider.manifest(), **preview}, indent=2) + '\n')
        if not args.execute:
            print('Preview only: no inference calls made.')
            print(f'Model: {args.model}; endpoint: {args.endpoint}; mode: {args.mode}')
            print('Limits: 24 model calls across six trials; $0.25 aggregate admission cap.')
            print(f"Per-call reservation: ${preview['per_call_reservation_microdollars'] / 1_000_000:.6f}")
            if args.preview_file:
                print(f'Full request preview: {args.preview_file}')
            return 0
        # Exclusive creation also closes the race between argument check and open.
        with args.db.open('x'):
            pass
        with Store(args.db) as store:
            report = run_batch(store, provider)
        report_path = args.db.with_suffix('.report.json')
        with report_path.open('x') as output:
            output.write(json.dumps(report, indent=2) + '\n')
        print(f"Completed {report['model_calls']} model calls; ledger spend ${report['actual_microdollars'] / 1_000_000:.6f}.")
        for trial in report['trials']:
            label = 'informative' if trial['informative'] else 'control'
            score = trial['score']
            print(f"Pair {trial['pair']} {label}: evidence-linked delivery={score['success']}; final holder={score['final_holder']}")
        print(f'Full evidence: {args.db}; report: {report_path}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
