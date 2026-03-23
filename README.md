# catvoleiclubs

We will make a program that builds a list of volleyball clubs from this page:

[Catalonia volleyball clubs listing](https://resultadosvoleibol.isquad.es/listado_clubs.php?seleccion=0&id=2423&id_ambito=0&id_territorial=17&id_superficie=1&iframe=0&id_categoria=163&id_competici)

## Project setup

This repository is prepared to work with `uv`.

```bash
uv sync
uv run playwright install chromium
uv run catvoleiclubs
```

## Current status

The current Playwright iteration uses a fixed source page in code and saves each club page as an HTML file inside `output/clubs/`.
It also stores a local cache file in `output/clubs_cache.json`. The club list page is reused for one month, and each club page is reused for one year.

```bash
uv run catvoleiclubs
```

## IntelliJ / PyCharm

If you want to run or debug from IntelliJ:

1. Set the project interpreter to [`.venv\Scripts\python.exe`](C:\Users\roger\Documents\git\catvoleiclubs\.venv\Scripts\python.exe).
2. Mark the [`src`](C:\Users\roger\Documents\git\catvoleiclubs\src) folder as a Sources Root.
3. Create a Python run configuration for module `catvoleiclubs`.

After that, Run and Debug should work from the IDE.
