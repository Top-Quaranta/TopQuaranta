"""Every mail a person receives looks and reads like the same sender.

# Spec: docs/architecture/comptes.md
"""

import re
from pathlib import Path

PLANTILLES = sorted(
    p
    for p in (Path(__file__).parents[1] / "templates" / "comptes").glob("email_*.html")
    if p.name not in {"email_base.html", "email_newsletter_top.html"}
)
# Internal words that mean nothing to an artist, plus the vetoed «rànquing».
ARGOT = re.compile(r"rànquing|pipeline|\bcron\b|\bstaff\b", re.IGNORECASE)


def test_all_transactional_mails_share_the_base_layout():
    assert PLANTILLES
    for p in PLANTILLES:
        assert '{% extends "comptes/email_base.html" %}' in p.read_text(), p.name


def test_mails_to_people_carry_no_internal_jargon():
    for p in PLANTILLES:
        if p.name.startswith(("email_admin_", "email_staff_")):
            continue  # those go to staff
        visible = re.sub(r"{[{%].*?[%}]}", "", p.read_text())
        assert not ARGOT.search(visible), (p.name, ARGOT.search(visible).group())
