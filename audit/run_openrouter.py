"""Run closed models through OpenRouter.

    python -m audit.run_openrouter --dry-run
    python -m audit.run_openrouter --limit 3
"""

import argparse
import os
import sys

from . import common

BASE_URL = "https://openrouter.ai/api/v1"
KEY_NAMES = ("OPENROUTER_KEY", "OPENROUTER_API_KEY")
# Listed by OpenRouter on 2026-12-05. Change with --models.
DEFAULT_MODELS = ["openai/gpt-6.2-sol-pro", "anthropic/claude-sonnet-5.5", "google/gemini-4-hydrogen"]


def api_key():
    for name in KEY_NAMES:
        if os.environ.get(name):
            return os.environ[name]
    env = common.ROOT / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8-sig").splitlines():
            name, _, rest = line.partition("=")
            if name.strip() in KEY_NAMES and rest.strip():
                return rest.strip().strip('"')
    return None


def ask(client, model, prompt):
    res = client.chat.completions.create(
        model=model, max_tokens=common.MAX_TOKENS, temperature=0,
        messages=[{"role": "user", "content": prompt}])
    if not res.choices:
        raise ValueError(f"no answer returned: {getattr(res, 'error', None)}")
    choice = res.choices[0]
    usage = res.usage.model_dump() if res.usage else {}
    return choice.message.content or "", choice.finish_reason, res.model, usage


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--models", nargs="+", default=DEFAULT_MODELS)
    p.add_argument("--run", default=common.today(), help="label for this run (default: today)")
    p.add_argument("--limit", type=int, help="only the first N requests, to try it cheaply")
    p.add_argument("--max-usd", type=float, default=1.0,
                   help="stop once this invocation has cost this much (default: 1)")
    p.add_argument("--dry-run", action="store_true", help="count requests, send nothing")
    p.add_argument("--prompts", default=str(common.PROMPTS),
                   help="prompts CSV to use (default: data/prompts.csv)")
    args = p.parse_args()

    todo = common.pending(args.models, common.load_prompts(args.prompts),
                          common.load_responses(), args.run)
    if args.limit is not None:
        todo = todo[:args.limit]
    print(f"{len(todo)} requests for run {args.run}")
    if args.dry_run or not todo:
        return
    token = api_key()
    if not token:
        sys.exit("Set OPENROUTER_KEY (a new terminal is needed after adding it), or put it in .env.")
    try:
        import openai
    except ImportError:
        sys.exit("Install the SDK first: python -m pip install -r requirements.txt")
    # The SDK itself retries timeouts, rate limits and server errors.
    client = openai.OpenAI(base_url=BASE_URL, api_key=token, timeout=180, max_retries=3)

    failed = 0
    spent = 0.0
    for n, (model, item) in enumerate(todo, 1):
        try:
            text, reason, served, usage = ask(client, model, item["prompt"])
        except openai.AuthenticationError:
            sys.exit("OpenRouter rejected the key (HTTP 401).")
        except openai.APIStatusError as e:
            if e.status_code == 402:
                sys.exit("Not enough OpenRouter credit (HTTP 402). Add credit or use a :free model.")
            failed += 1
            print(f"  failed {model} {item['id']} {item['variant']}: HTTP {e.status_code} {e.message}")
            continue
        except (openai.APIConnectionError, ValueError) as e:
            failed += 1
            print(f"  failed {model} {item['id']} {item['variant']}: {e}")
            continue
        cost = usage.get("cost") or 0.0
        spent += cost
        common.append({**common.record(model, item, args.run, text, reason, served), "usage": usage})
        out = usage.get("completion_tokens")
        print(f"{n}/{len(todo)} {model} {item['id']} {item['variant']} "
              f"{reason} {out} tokens ${cost:.4f} (total ${spent:.4f})")
        if spent >= args.max_usd:
            sys.exit(f"Stopped at the --max-usd limit of ${args.max_usd}. Run again to continue.")
    if failed:
        sys.exit(f"{failed} failed. Run the same command again to retry them.")


if __name__ == "__main__":
    main()
