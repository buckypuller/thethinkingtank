# The Thinking Tank

A public library of prompts and research records for checking technical calculations, reviewing scientific evidence and independently testing our own findings.

## Preview the website

On a Mac, double-click [preview.command](preview.command) in Finder. It opens the site in your browser and serves only `web/` on your computer. Press Control-C in Terminal to stop it. The preview uses Python 3 with no extra packages.

Alternatively, run this from the project root and open [localhost:8000](http://127.0.0.1:8000/).

```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory web
```

Edit [web/index.html](web/index.html) and the individual section pages directly. They share [style.css](web/style.css) and the original [brand artwork](web/assets/).

## Publish the website

Only [web/](web/) goes to Netlify. The [configuration](netlify.toml) sets the publish directory. There is no build step. Keep drafts, unreleased data and private submissions outside this directory. Before launch, verify that the corrections mailbox receives messages and that the publication disclosure reflects the process in use.

For the first release, add a landing page at `web/papers/<id>/index.html` and a permanent copy under `web/papers/<id>/<version>/`. Include the review, response, sources and revision history. Update the [papers index](web/papers/index.html), [homepage](web/index.html) and [RSS feed](web/feed.xml). Record material changes in the [correction log](web/corrections/index.html) and keep prior versions available.

## Run a study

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

This library is designed for manual use. It contains no agent harness.
# thethinkingtank
