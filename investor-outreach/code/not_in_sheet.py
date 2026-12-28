"""Late dedupe: is this email absent from the outreach Sheet?

Input: email, lookup (result of a Sheets lookup-row by Email). Substring match on
the serialised result is deliberate: tolerant of column order and formatting.
Fails closed: a lookup that never arrived or returned an error counts as "may be in the Sheet".
"""
import json


def not_in_sheet(email, lookup):
    email = (email or "").strip().lower()
    if not email or lookup is None or (isinstance(lookup, dict) and (lookup.get("error") or lookup.get("errors"))):
        return False
    return email not in json.dumps(lookup, default=str).lower()


def handler(context):
    return {"not_in_sheet": not_in_sheet(context.get_input("email"), context.get_input("lookup"))}
