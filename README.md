# Ventauto

[![CI](https://github.com/titiabdelghafour8-lab/ventauto/actions/workflows/ci.yml/badge.svg)](https://github.com/titiabdelghafour8-lab/ventauto/actions/workflows/ci.yml)

Système de gestion commerciale (vente et après-vente) de **Ventauto**, distributeur automobile
à Casablanca : étude de cas **MERISE** (Prof. S. Baina) puis implémentation sur
**Oracle Autonomous Database / APEX**.

| | |
|---|---|
| Spécifications | [docs/specs/SPECIFICATIONS.md](docs/specs/SPECIFICATIONS.md) |
| Feuille de route (phases P1 → P10) | [docs/PHASES.md](docs/PHASES.md) |
| Étape 1 — étude préalable | [docs/etape1/](docs/etape1/README.md) |
| Décisions d'architecture | [docs/adr/](docs/adr/) |
| Rapport (PDF, DOCX) | [Releases](https://github.com/titiabdelghafour8-lab/ventauto/releases) — publié par la CI sur chaque tag `etape1-v*` ; localement `make report` |
| Guide des diagrammes | [docs/guide-diagrammes.md](docs/guide-diagrammes.md) |
| Contribuer | [CONTRIBUTING.md](CONTRIBUTING.md) |

## Organisation du dépôt

```
model/              Modèle MERISE (YAML) — source unique de vérité
  regles.yaml         règles de gestion RGxx
  hypotheses.yaml     hypothèses complémentaires Hxx
  actuel/             MCD et flux de la situation actuelle
docs/
  etape1/             livrables L1 → L16
  generated/          dictionnaires et sources DOT générés (ne pas éditer)
  sources/            sources DOT éditées à la main (organigramme…)
  diagrams/           SVG rendus par Graphviz (marqués par le hash de leur source)
  specs/ adr/         spécifications et décisions d'architecture
tools/merise/       outillage Python : validation, génération, rendu
tools/report/       assemblage du rapport Word (manifestes dans report/)
report/             manifestes des rapports (chapitres, annexes)
tests/              tests de l'outillage, du modèle et de la documentation
```

## Démarrage

```bash
python -m pip install -e ".[dev]"
make check     # lint, typage, tests, modèle, docs et images à jour, lisibilité des diagrammes
make render    # régénère docs/generated et docs/diagrams (Graphviz requis)
make report    # construit build/rapport/Ventauto-Etape1.docx (Pandoc + Graphviz requis)
```

Sous Windows sans `make` :

```powershell
python -m merise check model --strict
python -m merise build model docs/generated
python -m merise render docs/generated docs/sources -o docs/diagrams
python -m report build report/etape1.yaml
python -m pytest
```
