#!/usr/bin/env python3
"""Add an overview page and links between the changes to changes.pdf.

Usage: diff-navigation.py <latexdiff output> <base revision>

Called by `make diff`, edits the latexdiff output in place. Several edits in the
same paragraph, list item or caption count as one change, and so does a longer
block of new text. The commands used here are defined in diff-preamble.tex.

Also fixes the latexdiff markup of added and removed table rows, which would
otherwise stop the build.
"""
import re
import subprocess
import sys
from bisect import bisect_left

BEGIN_DOCUMENT = "\\begin{document}"

COMMENT = re.compile(r"(?<!\\)((?:\\\\)*)(%.*)")
# Removed text directly followed by its replacement is one change.
REPLACEMENT = re.compile(
    r"\\DIF(?:add|del|mod)end(?:FL)?\b[\s%]*\\DIF(?:add|del|mod)begin(?:FL)?\b"
)
CHANGE = re.compile(r"\\DIF(?:add|del|mod)begin(?:FL)?\b[\s%]*")
BLOCK_END = re.compile(r"\n[ \t]*\n|\\(?:begin|end)\{[^}]*\}|\\item\b")
# The arguments of these commands also end up in the table of contents, the list
# of figures etc., so the links are placed behind them. In front of a heading,
# they could end up on the previous page.
MOVING = re.compile(
    r"\\(?:caption|captionof|chapter|(?:sub){0,2}section|(?:sub)?paragraph|addchap|addsec|acro)\b\*?"
)
ARGUMENT = re.compile(r"[\s%]*([\[{])")
MARKER = re.compile(r"\\DIF(?:add|del|mod)(?:begin|end)(?:FL)?\b\s*")
# These commands must come first in a table row or cell. latexdiff redefines its
# markers to also mark \includegraphics, so they are no longer allowed before them.
ROW_START = re.compile(
    rf"(?:{MARKER.pattern}[\s%]*)+"
    r"(?=\\(?:(?:top|mid|bottom|cmid|special)rule|hline|cline|addlinespace|multicolumn"
    r"|rowcolor|arrayrulecolor)\b)"
)
ADDED_OR_MARKER = re.compile(rf"\\DIFadd(?:FL)?\{{|{MARKER.pattern}")
CELL_START = re.compile(r"\\\\|(?<!\\)&|\\begin\{")
# \cmidrule with its arguments, which latexdiff marks as text.
CMIDRULE = re.compile(
    r"\\cmidrule\b(?:\\DIF\w+\s*|\[[^\]]*\]|\([^)]*\)|\{(?:[^{}]|\{[^{}]*\})*\})*"
)


def mask_comments(text):
    """Overwrite comments, in which latexdiff keeps removed commands, with %."""
    return COMMENT.sub(lambda m: m[1] + "%" * len(m[2]), text)


def fix_cmidrule(match):
    """Remove the markup from the arguments of a \\cmidrule."""
    rule = re.sub(r"\\DIFdel(?:FL)?\{[^{}]*\}", "", match[0])
    rule = re.sub(r"\\DIFadd(?:FL)?\{([^{}]*)\}", r"\1", rule)
    return MARKER.sub("", rule)


def fix_tables(text):
    """Move the latexdiff markers in tables to places where LaTeX allows them."""
    text = CMIDRULE.sub(fix_cmidrule, text)
    masked = mask_comments(text)
    for match in reversed(list(ROW_START.finditer(masked))):
        start, end = match.span()
        # Mark the first added text of the row instead. A new rule alone is not marked.
        last_marker = MARKER.findall(match[0])[-1]
        added = ADDED_OR_MARKER.search(masked, end)
        if "begin" in last_marker and added and added[0].endswith("{"):
            text = text[: added.start()] + last_marker + text[added.start() :]
        # latexdiff drops the \\ of a removed row, but the next row needs it.
        cell = max((m.end() for m in CELL_START.finditer(masked, 0, start)), default=0)
        row_end = r"\\ " if r"\DIFdel" in MARKER.sub("", masked[cell:start]) else ""
        text = text[:start] + row_end + MARKER.sub("", text[start:end]) + text[end:]
    return text


def arguments_end(text, pos):
    """Return the end of the [...] and {...} arguments that start at pos."""
    while argument := ARGUMENT.match(text, pos):
        pos = argument.end()
        closing = "]" if argument[1] == "[" else "}"
        depth = 0
        while pos < len(text) and (depth or text[pos] != closing):
            if text[pos] == "\\":
                pos += 1
            elif text[pos] == "{":
                depth += 1
            elif text[pos] == "}":
                depth -= 1
            pos += 1
        pos += 1
    return pos


def find_changes(text, body):
    """Return the position for the links of every change after body."""
    moving = [(m.start(), arguments_end(text, m.end())) for m in MOVING.finditer(text, body)]
    block_ends = [m.start() for m in BLOCK_END.finditer(text, body)]
    changes = {}
    for match in CHANGE.finditer(text, body):
        block = bisect_left(block_ends, match.start())
        pos = next((end for start, end in moving if start <= match.end() < end), match.start())
        changes.setdefault(block, pos)
    return sorted(set(changes.values()))


def git(*args):
    result = subprocess.run(["git", *args], check=True, stdout=subprocess.PIPE, text=True)
    return result.stdout.splitlines()


def escape(text):
    return re.sub(r'[\\{}&%$#_~^"-]', lambda m: f"\\char{ord(m[0])}{{}}", text)


def overview(base, count):
    links = "\n".join(f"\\DIFchangelink{{{n}}}" for n in range(1, count + 1))
    page = f"""
\\def\\DIFchangecount{{{count}}}
\\DIFoverview{{{escape(base)}}}
\\par\\medskip\\noindent
{links or "No changes in the text."}
"""
    # git quotes special characters in the names, which LaTeX might not support.
    files = git("diff", "--name-only", base, "--", "figures", "data")
    files += git("ls-files", "--others", "--exclude-standard", "--", "figures", "data")
    if files:
        items = "\n".join(f"\\item {escape(file)}" for file in files)
        page += f"""\\subsection*{{Changed files in figures and data (may not be marked in the text)}}
\\begin{{itemize}}
{items}
\\end{{itemize}}
"""
    return page + "\\cleardoublepage\\linenumbers\n"


def main():
    path, base = sys.argv[1:]
    with open(path, encoding="utf-8") as file:
        text = fix_tables(file.read())
    # Mask everything that must not be matched, without changing the positions.
    masked = mask_comments(text)
    body = masked.index(BEGIN_DOCUMENT) + len(BEGIN_DOCUMENT)
    masked = REPLACEMENT.sub(lambda m: "%" * len(m[0]), masked)
    changes = find_changes(masked, body)
    for n, pos in reversed(list(enumerate(changes, 1))):
        text = f"{text[:pos]}\\DIFchange{{{n}}}{text[pos:]}"
    text = text[:body] + overview(base, len(changes)) + text[body:]
    with open(path, "w", encoding="utf-8") as file:
        file.write(text)


main()
