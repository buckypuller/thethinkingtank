# The Thinking Tank

A public library of prompts and research records for checking technical calculations, reviewing scientific evidence and independently testing our own findings.

## Preview the website and research

On a Mac, double-click [preview.command](preview.command) in Finder. Choose **markdown/** on the local homepage, then open a document. The local reader needs Python 3.9 or later and Pandoc 3 (`brew install pandoc` on macOS). No Python packages, network access or external fonts are needed to build the pages. Press Control-C in Terminal to stop the server.

To open the [California vapor intrusion example](projects/ca-vapor-intrusion/examples/formatting.md) directly, run this from the project root.

```sh
./preview.command projects/ca-vapor-intrusion/examples/formatting.md
```

Run `python3 build.py` to build without a server. Open `.preview/reader/index.html` in a browser. After editing Markdown, run the build again and refresh. A failed build keeps the previous preview intact. To preview only the public files without Pandoc, run `./preview.command --public`.

The reader builds tracked and new, non-ignored Markdown files outside `web/`, skipping hidden directories and symlinks. It mirrors their paths under `.preview/reader/`. This directory includes original Markdown and draft material. Keep it local. Serving the site from `web/` does not hide files in a public Git repository.

## Write a research document

Use ordinary Markdown. Existing prompts need no changes. The reader gives assembled prompts a single page title, with their original sections underneath. Copy Markdown and Download Markdown preserve the source, including the exact prompt text.

- Optionally add YAML fields at the top of a document, as in the [worked example](projects/ca-vapor-intrusion/examples/formatting.md). Quote versions like `"1.0"`. The status is a display label and never triggers publication.
- Link to another document by relative path, for example `[Study brief](../brief.md)`. Use a stable finding ID such as `## Finding F-001. Units {#F-001}`. Cite a finding with `[Check the units](paper.md#F-001)`.
- Use `$...$` for inline math and `$$...$$` for display equations. The reader renders native MathML. Use fenced code blocks with the language name for code.
- Use pipe tables with `---:` for numeric columns. Put a blank line and `Table: Caption text` after a table. Place a local image such as `![Caption](figure.svg)` in its own paragraph for a numbered figure.
- Use `[^note]` and a matching `[^note]: Explanation` for footnotes. Set `bibliography: sources.bib` in the YAML header to use citations such as `[@ca2023, p. 4]`. Bibliographies must be local BibTeX, BibLaTeX or CSL JSON files.

The renderer disables raw HTML and skips external images, unsupported file links and paths outside the checkout. The page layout and research styles live in `publishing/` and share [style.css](web/style.css) and [the original artwork](web/assets/) with the public pages. Run `python3 -m unittest discover -s tests -v` to check the renderer.

## Publish the website

Only [web/](web/) goes to Netlify. The [configuration](netlify.toml) sets the publish directory. There is no public build step. Edit [web/index.html](web/index.html) and the individual section pages directly. Keep drafts, unreleased data and private submissions outside this directory. Before launch, verify that the corrections mailbox receives messages and that the publication disclosure reflects the process in use.

For the first release, add a landing page at `web/papers/<id>/index.html` and a permanent copy under `web/papers/<id>/<version>/`. Include the review, response, sources and revision history. Update the [papers index](web/papers/index.html), [homepage](web/index.html) and [RSS feed](web/feed.xml). Record material changes in the [correction log](web/corrections/index.html) and keep prior versions available.

## Run one automated study

From the repository root, run `python3 -m harness 2` for the [EPA drinking water pilot](projects/epa-drinking-water-disinfection/brief.md). The [runner guide](harness/README.md) covers prerequisites, other candidates, private outputs and review boundaries.

## Run a study manually

1. Copy the [project brief](templates/brief.md) into a new folder under [projects](projects/README.md). Define the question, scope and evidence that could change the conclusion.
2. Start a [run record](templates/run.md). Assemble one Markdown prompt in this order. Copy the full text of the [shared standards](prompts/standards.md), the selected prompt below and the completed project brief. Save that exact text with the run.
3. Send the assembled prompt and listed inputs to a research thread. Supply prior outputs explicitly. A link to a local file alone will not give a separate thread access.
4. Save the result, evidence and any follow-up instructions. Record coverage and outstanding questions before advancing.
5. Before publication, give a separate reviewer a fresh thread and a frozen copy of the evidence. Follow the independent review process below. Publish the review and disposition alongside the paper.

## Prompt library

| Task | Question | Starting material |
| --- | --- | --- |
| [Technical audit, Level 1](prompts/technical-audit/01-reproduction.md) | Do the stated methods produce the published results? | Versioned methods, inputs and outputs |
| [Technical audit, Level 2](prompts/technical-audit/02-provenance.md) | Did the authors derive and apply each input correctly? | Level 1 results and underlying references |
| [Technical audit, Level 3](prompts/technical-audit/03-validity.md) | Does the evidence support the assumptions in this application? | Level 2 source trails plus the scientific review prompt |
| [Scientific review](prompts/scientific-review.md) | What does the available evidence support? | Standalone question or Level 3 claims |
| [Independent review](prompts/independent-review.md) | Which of our findings survive independent testing? | Original materials first, then the frozen study and supporting work |

For Level 3, insert the full scientific review prompt after the Level 3 prompt. For independent review, use a neutral brief and withhold the authors' conclusions until the reviewer records an initial assessment.

## Contributing

For a proposed correction, identify the study and run, cite the exact source location, show the disputed step and explain what changes. Preserve prior releases and record corrections in a new run. Include a competing explanation where one is plausible.
