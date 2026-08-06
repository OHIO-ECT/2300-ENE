"""
Paste the freshly built ENE links into README.md.

Run build_part1.py / build_part2.py first, then this. It replaces every
existing `https://www.its.ohio.edu/ene/#...` link in the README (or the
{{PART1_URL}} / {{PART2_URL}} placeholders on a first run) with whatever is
in tools/out/*.url, so regenerating a starter project never leaves the
write-up pointing at the previous one.
"""

import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(REPO, "tools", "out")
README = os.path.join(REPO, "README.md")

# Each README link is tagged by the text of the link that carries it, so a
# blind regex can never swap Part 1's URL into Part 2's link.
TARGETS = [
    ("Part 1", "part1.url", ("WiFi - Part 1 project in ENE", "Part 1 starter project")),
    ("Part 2", "part2.url", ("WiFi - Part 2 project in ENE", "Part 2 starter project")),
]

PLACEHOLDER = {"part1.url": "{{PART1_URL}}", "part2.url": "{{PART2_URL}}"}


def main():
    text = open(README, encoding="utf-8").read()
    total = 0
    for label, url_file, link_texts in TARGETS:
        path = os.path.join(OUT, url_file)
        if not os.path.exists(path):
            sys.exit("missing %s - run the build script first" % path)
        url = open(path, encoding="utf-8").read().strip()
        if not url.startswith("https://www.its.ohio.edu/ene/#"):
            sys.exit("%s does not look like an ENE link" % path)

        n = 0
        for link_text in link_texts:
            pattern = re.compile(
                r"(\[" + re.escape(link_text) + r"\]\()[^)]*(\))")
            text, k = pattern.subn(lambda m: m.group(1) + url + m.group(2), text)
            n += k
        text = text.replace(PLACEHOLDER[url_file], url)
        print("%s: %d link(s) updated, %d chars" % (label, n, len(url)))
        total += n

    if "{{PART" in text:
        sys.exit("a {{...}} placeholder survived - check the link texts")
    open(README, "w", encoding="utf-8", newline="\n").write(text)
    print("wrote %s" % README)


if __name__ == "__main__":
    main()
