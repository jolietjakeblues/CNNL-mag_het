"""Maak de GitHub Pages-versies en de artifact-versies uit de bronbestanden.

De bronbestanden missen bewust het HTML-skelet. Dit script zet het skelet en een
kleine basisreset eromheen, en schrijft twee versies van elke pagina:
- de GitHub Pages-versie, met lokale links tussen de pagina's;
- de artifact-versie in build/artifact/, met de claude.ai-links, om te publiceren.

Gebruik:  python maak-index.py
"""
from pathlib import Path

HIER = Path(__file__).parent

# bronbestand -> (Pages-bestand, beschrijving)
PAGINAS = {
    "start.html": (
        "index.html",
        "Startpagina: auteursrecht en beelden op Collectie Nederland nieuw (CN.nl 2.0), met keuzehulp, uitleg en stand van zaken.",
    ),
    "keuzehulp.html": (
        "keuzehulp/index.html",
        "Keuzehulp: mag een auteursrechtelijk beschermd werk getoond worden op Collectie Nederland?",
    ),
    "beeldroutes.html": (
        "beeldroutes/index.html",
        "Embedden, framen, thumbnails en hosten naast elkaar, met het NDE-datasetregister en de freeze.",
    ),
    "kunstcollectie.html": (
        "kunstcollectie/index.html",
        "De RCE-Kunstcollectie op CN.nl 2.0: de route van de bezoeker en de route van de gegevens.",
    ),
}

# Artifact-links tussen de pagina's, met het pad naar de Pages-versie vanuit elk Pages-bestand
ARTIFACTS = {
    "https://claude.ai/artifact/7TESsFsJLE21mKETGqLRGg": "index.html",
    "https://claude.ai/artifact/F1HRxLwFM1q3NXegzsKrrM": "keuzehulp/index.html",
    "https://claude.ai/artifact/82Pj6LJuopa5X38inneiat": "beeldroutes/index.html",
    "https://claude.ai/artifact/1yie75NMAUoYt6LSYjuU8u": "kunstcollectie/index.html",
}

ARTIFACT_MAP = HIER / "build" / "artifact"


def lokale_link(van, naar):
    """Relatief pad van het ene Pages-bestand naar het andere, zonder 'index.html'."""
    omhoog = "../" * van.count("/")
    doel = naar.removesuffix("index.html")
    return (omhoog + doel) or "./"


RESET = """
/* Basisreset */
:root { color-scheme: light; padding-top: env(safe-area-inset-top, 0px); padding-bottom: env(safe-area-inset-bottom, 0px); }
body { margin: 0; }
img { max-width: 100%; }
[hidden] { display: none !important; }
"""

HEAD = """<!DOCTYPE html>
<html lang="nl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="description" content="{beschrijving}">
"""


def document(head, body, beschrijving):
    return HEAD.format(beschrijving=beschrijving) + head + "</style>\n</head>\n<body>\n" + body.rstrip() + "\n</body>\n</html>\n"


def schrijf(pad, tekst):
    pad.parent.mkdir(parents=True, exist_ok=True)
    pad.write_text(tekst, encoding="utf-8", newline="\n")


for bron, (doel, beschrijving) in PAGINAS.items():
    src = (HIER / bron).read_text(encoding="utf-8")
    head, body = src.split("</style>\n", 1)
    head = head.replace('<meta name="claude:viewport-fit-sides" content="cover">\n', "")
    head = head.replace("<style>\n", "<style>" + RESET, 1)

    schrijf(ARTIFACT_MAP / bron, document(head, body, beschrijving))

    pages_body = body
    for url, naar in ARTIFACTS.items():
        pages_body = pages_body.replace(url, lokale_link(doel, naar))
    schrijf(HIER / doel, document(head, pages_body, beschrijving))
    print(f"{doel} en build/artifact/{bron} bijgewerkt")
