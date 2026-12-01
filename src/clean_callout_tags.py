"""
Bespoke post-processing script to fix callout box headers and clean crossrefs.
"""

import sys
import yaml

from pathlib import Path
from panflute import *

with open(Path(__file__).parent.parent / "_quarto.yml", "r") as f:
    CUSTOM_CALLOUTS = {
        f"callout-{c}" for c in yaml.safe_load(f)["custom-callout"]
    }  # needs to be kept updated manually!


def print_elem(elem):
    """
    Print an element in a nice tree format to stderr.
    stdout can't be used because apparently Pandoc uses that.
    Debug use only.
    """
    s = str(elem)
    indented = ""
    indent_level = 0
    tab = "  "
    for c in s:
        if c == "(":
            indent_level += 1
            indented += "(\n" + tab * indent_level
        elif c == ")":
            indent_level -= 1
            indented += "\n" + tab * indent_level + ")"
        else:
            indented += c
    indented += "\n"
    sys.stderr.write(indented)


def callout_class_to_header(s):
    # name shadowing causes issues for these because they're not tagged
    if s == "callout-soln":
        return "Solution"
    if s == "callout-pf":
        return "Proof"

    return " ".join(c.capitalize() for c in s.split("-")[1:])


def fix_callout(elem, doc):
    if (
        type(elem) == Div  # look at divs only
        and len(set(elem.classes) & CUSTOM_CALLOUTS) == 1  # div is a custom callout
    ):
        callout_type = next(iter(set(elem.classes) & CUSTOM_CALLOUTS))
        if callout_type != "callout-changelog":
            elem.content[0].content[1].content[0].content[0] = Str(
                callout_class_to_header(callout_type)
            )  # Replaces the Note tag with the actual callout name

        if (
            type(elem.content[-1].content[-1]) == Div
            and len(set(elem.content[-1].content[-1].classes) & CUSTOM_CALLOUTS) == 1
        ):
            # Formatting is weird when div ends with a nested div
            elem.content[-1].content.append(Para(Str("")))

        return elem
    elif type(elem) == Link and any(type(c) == Span for c in elem.content):
        elem.content = [c for c in elem.content if type(c) == Span]


def main(doc=None):
    return run_filter(fix_callout, doc=doc)


if __name__ == "__main__":
    main()
