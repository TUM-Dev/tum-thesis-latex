# LaTeX template for TUM theses

This is a LaTeX template created according to the guidelines for TUM informatics theses in WS 2022. **Always check the [current formatting guidelines][thesis-guidelines] before you hand in.** See [`build/main.pdf`][sample-pdf] for an example PDF created with this template.

Comments & contributions are welcome!

## Quickstart

 * [Download][template-download] and extract the template, or upload it to an online editor such as [Overleaf][overleaf] or [TUM ShareLaTeX][tum-sharelatex]. If you prefer to use Git, just clone/fork the repository.
If your editor supports compiling LaTeX, set it up to use `pdflatex` and `biber`. Set the master document to `main.tex`. Alternatively, you can use the provided Makefile to generate a PDF in the `build` directory (requires `latexmk`).
 * To use Visual Studio Code install the [LaTeX Workshop](https://marketplace.visualstudio.com/items?itemName=James-Yu.latex-workshop) extension. Then as soon as you click on "Save" it automatically compiles your thesis for you without having to configure anything.
 * Look for `TODO` comments in the provided files. Start at `main.tex`.

## Review workflow with your advisor

Your advisor wants to give feedback on what is new, not search for the changes by comparing two PDFs. So CI builds `changes.pdf` on every push: your thesis with everything changed since the last review marked up. Added text is blue, removed text is struck out in red, and all lines are numbered, so feedback can point to "l. 312". The first page links to every change, and links in the margin jump from one change to the next.

Give your advisor access to the repository. They can then download the newest PDFs at any time, without you sending files:

 * GitHub: `https://github.com/<user>/<repo>/releases/latest/download/main.pdf` and `.../changes.pdf`
 * GitLab: `https://<gitlab-host>/<group>/<repo>/-/jobs/artifacts/master/raw/build/changes.pdf?job=pdf` (same for `main.pdf`)

The workflow then is:

 1. Push your work. Your advisor reviews `changes.pdf` whenever it suits them and sends you feedback.
 2. When you receive the feedback, tag the version they reviewed, so the next `changes.pdf` starts from there:
    ```sh
    git tag review-$(date +%F) && git push origin review-$(date +%F)
    ```
    If you pushed new commits in the meantime, append the reviewed commit to `git tag` (GitHub shows it in the release notes).

Until the first `review-*` tag exists, CI builds only `main.pdf`.

To build `changes.pdf` locally, run `make diff` (needs `git`, `python3` and `latexdiff`, which is included in TeX Live). `make diff BASE=<rev>` compares against any other commit, branch or tag, e.g. `make diff BASE=HEAD~3`. `make wip` builds `wip.pdf` with only your uncommitted changes marked up.

If you are new to LaTeX, the [Overleaf Documentation][overleaf-learn] or the [LaTeX Wikibook][latex-wikibook] might help.

If you still have problems with the template, feel free to [create an issue][issue]. For general LaTeX questions, use [TeX StackExchange][tex-se].

## PDF/A check

The template creates a PDF/A-2u file, an archival format that the TUM University Library recommends for publishing on [mediaTUM][ub-ediss]. Images, fonts or packages you add can break this. `make pdfa` builds the PDF, checks it with [veraPDF][verapdf] ([installation guide][verapdf-install]) and lists the failed rules, which are explained in the [veraPDF rule docs][verapdf-rules]. CI runs the same check on every push.

## License

[![Creative Commons License][license-image]][license]

This template is licensed under a [Creative Commons Attribution-ShareAlike 4.0 International License][license], meaning that:

 * You can share (copy, redistribute) and adapt (remix, transform, build upon) this template for any purpose, even commercially.
 * If you share the template or a modified (derived) version of it, you must attribute the template to the original authors ([Florian Walch and contributors][template-authors]) by providing a [link to the original template][template-url] and indicate if changes were made.
 * Any derived template has to use the [same][license] or a [compatible license][license-compatible].

The license **applies only to the template**; there are no restrictions on the resulting PDF file or the contents of your thesis.

[issue]: https://github.com/TUM-Dev/tum-thesis-latex/issues
[latex-wikibook]: https://en.wikibooks.org/wiki/LaTeX
[license-compatible]: https://creativecommons.org/compatiblelicenses
[license-image]: https://i.creativecommons.org/l/by-sa/4.0/88x31.png
[license]: https://creativecommons.org/licenses/by-sa/4.0/
[overleaf]: https://www.overleaf.com/
[sample-pdf]: https://raw.github.com/TUM-Dev/tum-thesis-latex/master/build/main.pdf
[overleaf-learn]: https://www.overleaf.com/learn
[ub-ediss]: https://www.ub.tum.de/en/ediss
[verapdf]: https://verapdf.org
[verapdf-install]: https://docs.verapdf.org/install/
[verapdf-rules]: https://github.com/veraPDF/veraPDF-validation-profiles/wiki/PDFA-Parts-2-and-3-rules
[tum-sharelatex]: https://sharelatex.tum.de/ldap/login
[template-authors]: https://github.com/TUM-Dev/tum-thesis-latex/graphs/contributors
[template-download]: https://github.com/TUM-Dev/tum-thesis-latex/archive/master.zip
[template-url]: https://github.com/TUM-Dev/tum-thesis-latex
[tex-se]: https://tex.stackexchange.com/
[thesis-guidelines]: https://www.cit.tum.de/en/cit/studies/students/thesis-completing-your-studies/informatics/
[wiki]: https://github.com/TUM-Dev/tum-thesis-latex/wiki/
