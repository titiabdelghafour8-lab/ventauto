# Contribuer à Ventauto

## Branches

| Branche | Rôle |
|---|---|
| `main` | Toujours livrable. Modifiée uniquement par Pull Request avec CI verte. |
| `dev/<membre>` | Branche de travail de chaque membre. Rebasée régulièrement sur `main`. |

Flux : travailler sur sa branche → `make check` → push → PR vers `main` → revue d'un autre
membre → fusion par **commit de merge** (pas de squash : les branches `dev/<membre>` sont
durables et restent ainsi ancêtres de `main`) → chacun se met à jour en avance rapide.

```bash
git fetch origin
git merge --ff-only origin/main   # ou `git rebase origin/main` si des commits locaux non poussés existent
```

Jamais de `push --force` sur une branche partagée ni sur `main`.

## Commits

Format [Conventional Commits](https://www.conventionalcommits.org/fr/) :
`feat(model): …`, `fix(mcd): …`, `docs(etape1): …`, `test(tools): …`, `ci: …`.
Un commit = un changement cohérent. Jamais de secret (wallet Oracle, mot de passe, `.env`).

## Vérifications locales

```bash
python -m pip install -e ".[dev]"
make check      # lint + typage + tests + validation du modèle + doc générée à jour
make render     # régénère docs/generated et les SVG de docs/diagrams (nécessite Graphviz)
```

Sous Windows sans `make` : `python -m merise check model` puis `python -m pytest`.

## Modifier le modèle MERISE

1. Éditer `model/**/*.yaml` (jamais les fichiers de `docs/generated/`).
2. `make render` régénère sources DOT, dictionnaires et images SVG.
3. Committer modèle **et** fichiers générés ensemble — la CI échoue sinon.

Toute nouvelle hypothèse va dans `model/hypotheses.yaml` avec sa justification ; toute
règle de gestion dans `model/regles.yaml` avec sa source dans l'énoncé.

## Diagrammes

Tout diagramme suit le [guide des diagrammes](docs/guide-diagrammes.md) : plan fixé dans le modèle
(`layout`), vues par domaine, porte de lisibilité (`make quality`) et rendu **regardé** avant fusion.

## Décisions d'architecture

Toute décision structurante fait l'objet d'un ADR dans `docs/adr/` (contexte, décision,
conséquences). Un ADR accepté n'est pas réécrit : il est remplacé par un nouvel ADR.

## Langue

Documentation, modèle et interface en français. Code Python de l'outillage en anglais.
