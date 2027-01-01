"""Export deterministic OpenAPI and a self-contained, offline HTML reference."""
import argparse
import html
import json
from pathlib import Path

from investment_ledger.http_api import app


def export(output: Path) -> None:
    schema = app.openapi()
    output.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(schema, indent=2, sort_keys=True) + "\n"
    (output / "openapi.json").write_text(raw, encoding="utf-8")
    sections = []
    for path, methods in sorted(schema["paths"].items()):
        for method, operation in sorted(methods.items()):
            heading = html.escape(f"{method.upper()} {path}")
            detail = html.escape(json.dumps(operation, indent=2, sort_keys=True))
            sections.append(f"<h2>{heading}</h2><pre>{detail}</pre>")
    models = html.escape(json.dumps(schema.get("components", {}), indent=2, sort_keys=True))
    page = (
        '<!doctype html><html lang="en"><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        '<title>ThinkNew Investments API</title>'
        '<style>body{font:16px system-ui;max-width:960px;margin:2rem auto;padding:1rem}'
        'pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#eee;padding:1rem}</style>'
        '<h1>ThinkNew Investments API</h1><p>Static contract; no live API requests.</p>'
        '<p><a href="openapi.json">OpenAPI JSON</a></p>'
        + "".join(sections) + f"<h2>Models and security</h2><pre>{models}</pre></html>"
    )
    (output / "index.html").write_text(page, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    export(parser.parse_args().output)
