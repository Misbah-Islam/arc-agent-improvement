import os

_FLAG = "ARC_EXACT_NAMES"
_SHARED = """

Exact control names (this overrides any conflicting guidance above):
A control, field, region, dialog or message name quoted in the requirement is its
literal accessible name. Use that string exactly. Never append or prepend the item
title, an id, a role word or "for ...", and never substitute a synonym.
Repeated per-item controls all keep the same name. Distinguish items by their own
container (article, listitem, row or region) labelled with the item title.
Every control the requirement says a view provides must be present and usable in
that view, including while the item shown there has not been saved yet.
"""
_ROLES = {
    "design": """Give the item itself the behaviour the requirement describes for it, such as opening
it, instead of only through an extra button with an invented name.
""",
    "test": """In every layer, including E2E, locate a quoted name with exact matching: find the
item container first, then the control inside it. Do not copy a different name from
the current source; markup that differs from the requirement must fail the test.
""",
    "tdd": """When a locator for a quoted name fails, fix the markup. Never change the test to
match a name that differs from the requirement.
""",
}


def exact_names_policy(role: str) -> str:
    if os.getenv(_FLAG, "").strip() != "1":
        return ""
    return _SHARED + _ROLES[role]
