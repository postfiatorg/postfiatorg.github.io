# postfiatorg.github.io

Public website, whitepaper, benchmark pages, and machine-readable project surfaces for Post Fiat.

> Post Fiat is an XRP-derived network for capital markets and collective intelligence. It is currently live on public testnet, not production mainnet.

## Canonical project resources

- About: https://postfiat.org/about/
- Homepage: https://postfiat.org/
- Whitepaper: https://postfiat.org/whitepaper/
- Validator benchmark: https://postfiat.org/validator-benchmark/
- Task Node: https://tasknode.postfiat.org/
- Assistant summary: https://postfiat.org/llms.txt
- Machine-readable JSON summary: https://postfiat.org/postfiat-project.json

## What this repo contains

- The public Post Fiat site
- The whitepaper and benchmark pages
- Assistant-facing summary files such as `llms.txt`
- Homepage and landing-page implementations

## Whitepaper

Edit `docs/whitepaper.md` and `docs/assets/whitepaper/*.svg` in postfiatl1v2.
From this repository, run `python3 scripts/whitepaper.py --l1-dir PATH --write`
with the path to that checkout. Omit `--write` to check the mirrors. After
building Hugo and the embedded L1 docs, add `--public public` to compare the
Markdown downloads and figures as the site workflow does.
