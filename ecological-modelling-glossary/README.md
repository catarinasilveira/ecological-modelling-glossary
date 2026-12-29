# Ecological modelling glossary

**[Open the glossary website](https://catarinasilveira.github.io/ecological-modelling-glossary/)**

Short definitions of the terms used in [Modelação Ecológica](https://tiagoamarques.github.io/EcologicalModellingHub/), with links to the lectures, study notes and apps that explain them.

The page is generated from [`terms.yml`](terms.yml). Every time that file changes on GitHub, the page is rebuilt and published.

## Change or add a term

1. Open [`terms.yml`](terms.yml) and select the pencil (**Edit this file**).
2. Change the term, or copy the block at the top of the file to add a new one.
3. Select **Commit changes**. The page updates in about a minute.

If there is a mistake in the file, the published page stays as it was, and the **Actions** tab says which term to fix.

## Files

| File | What it does |
|---|---|
| `terms.yml` | All the terms, definitions and links |
| `website/build.py` | Checks `terms.yml` and generates the page |
| `website/template.html`, `style.css`, `glossary.js` | The page's layout, style and search |
| `.github/workflows/glossary-pages.yml` | Tells GitHub to rebuild and publish after each change |

To preview on your computer, run `pip install pyyaml` and `python website/build.py`, then open `_site/index.html`.

## Sources

Based on the lectures of Modelação Ecológica (Faculdade de Ciências da Universidade de Lisboa) and [Ana Pedroso's notes](https://tiagoamarques.github.io/EcologicalModelling/). The definitions were written for this glossary and drafted with the help of Claude. The R functions shown were not run.
