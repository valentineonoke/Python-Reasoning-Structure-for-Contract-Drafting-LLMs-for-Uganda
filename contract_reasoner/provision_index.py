"""Unreviewed provision-level inventory, 2023 Cap. 284.

Sections 1–170 have an unreviewed outline. It is not a legal completeness
certification. Parent subsections and selected lettered items are listed.
"""

PROVISIONS = {
    1: ["1"],
    2: ["2(1)", "2(2)", "2(3)"],
    3: ["3(1)", "3(2)", "3(2)(a)", "3(2)(b)", "3(3)", "3(3)(a)", "3(3)(b)"],
    4: ["4(1)", "4(2)"],
    5: ["5(a)", "5(b)", "5(c)", "5(d)"],
    6: ["6(1)", "6(1)(a)", "6(1)(b)", "6(2)", "6(3)"],
    7: ["7"],
    8: ["8(1)", "8(2)", "8(3)"],
    9: ["9(1)", "9(2)", "9(3)", "9(3)(a)", "9(3)(b)", "9(3)(c)", "9(4)", "9(5)", "9(6)", "9(7)"],
    10: ["10(1)", "10(1)(a)", "10(1)(b)", "10(1)(c)", "10(2)"],
    11: ["11(1)", "11(2)", "11(3)"],
    12: ["12", "12(a)", "12(b)", "12(c)", "12(d)", "12(e)"],
    13: ["13(1)", "13(2)", "13(2)(a)", "13(2)(b)", "13(2)(c)", "13(3)", "13(4)", "13(5)"],
    14: ["14(1)", "14(1)(a)", "14(1)(b)", "14(1)(c)", "14(1)(d)", "14(1)(e)", "14(2)"],
    15: ["15(1)", "15(2)", "15(3)", "15(4)", "15(5)"],
    16: ["16(1)", "16(2)", "16(3)"],
    17: ["17"],
    18: ["18(1)", "18(1)(a)", "18(1)(b)", "18(1)(c)", "18(1)(d)", "18(1)(e)", "18(2)", "18(2)(a)", "18(2)(b)", "18(2)(c)", "18(2)(d)", "18(3)"],
    19: ["19(1)", "19(1)(a)", "19(1)(b)", "19(1)(c)", "19(2)", "19(3)", "19(4)"],
    20: ["20(1)", "20(2)", "20(3)"],
    21: ["21(1)", "21(2)", "21(2)(a)", "21(2)(a)(i)", "21(2)(a)(ii)", "21(2)(b)"],
    22: ["22"],
    23: ["23(1)", "23(2)"],
    24: ["24(1)", "24(2)", "24(3)", "24(4)"],
    25: ["25"],
    26: ["26"],
    27: ["27"],
    28: ["28"],
    29: ["29"],
    30: ["30(1)", "30(1)(a)", "30(1)(b)", "30(2)", "30(2)(a)", "30(2)(b)"],
    31: ["31"],
}


# Section/subsection identifiers from the same 2023 source. These are only an
# unreviewed outline, not an executable model of the listed provisions.
_SUBSECTION_COUNTS = {
    32: 2, 33: 3, 37: 3, 38: 5, 40: 3, 41: 6, 44: 2, 46: 4,
    49: 2, 52: 2, 53: 2, 57: 2, 60: 4, 61: 3, 63: 2, 64: 6,
    65: 7, 70: 2, 71: 2, 81: 2, 84: 2, 90: 4, 95: 4, 105: 3,
    108: 2, 110: 2, 112: 2, 113: 2,
}
_LETTERED_ITEMS = {
    33: ["33(2)(a)", "33(2)(b)", "33(2)(c)"],
    35: ["35(a)", "35(b)"], 39: ["39(a)", "39(b)"],
    51: ["51(a)", "51(b)", "51(c)"],
    53: ["53(2)(a)", "53(2)(b)", "53(2)(c)"],
    61: ["61(3)(a)", "61(3)(b)"],
    63: ["63(2)(a)", "63(2)(b)", "63(2)(c)", "63(2)(d)", "63(2)(e)", "63(2)(f)"],
    64: ["64(1)(a)", "64(1)(b)"], 65: ["65(4)(a)", "65(4)(b)"],
    68: ["68(a)", "68(b)", "68(c)"], 79: ["79(a)", "79(b)"],
    99: ["99(a)", "99(b)", "99(c)", "99(d)", "99(e)"],
    106: ["106(a)", "106(b)"], 109: ["109(a)", "109(b)", "109(c)"],
    112: ["112(1)(a)", "112(1)(b)"],
}
for _number in range(32, 114):
    if _number in _SUBSECTION_COUNTS:
        _entries = [f"{_number}({n})" for n in range(1, _SUBSECTION_COUNTS[_number] + 1)]
    else:
        _entries = [str(_number)]
    _entries.extend(_LETTERED_ITEMS.get(_number, []))
    PROVISIONS[_number] = _entries


# Later bailment and agency provisions, indexed from the 2023 Cap. 284
# version. As above, subparagraph inventories are unreviewed and may omit
# internal structure; no conclusion of legal completeness is implied.
_LATER_SUBSECTION_COUNTS = {
    114: 4, 116: 3, 121: 3, 122: 2, 124: 3, 125: 4, 129: 2,
    144: 2, 145: 2, 150: 2, 155: 2, 159: 2, 162: 2, 169: 2,
}
_LATER_LETTERED_ITEMS = {
    118: ["118(a)", "118(b)", "118(c)"],
    119: ["119(a)", "119(b)", "119(c)"],
    134: ["134(a)", "134(b)", "134(c)", "134(d)", "134(e)", "134(f)", "134(g)", "134(h)"],
    142: ["142(a)", "142(b)"],
    161: ["161(a)", "161(b)", "161(c)"],
    162: ["162(2)(a)", "162(2)(b)"],
}
for _number in range(114, 171):
    if _number in _LATER_SUBSECTION_COUNTS:
        _entries = [f"{_number}({n})" for n in range(1, _LATER_SUBSECTION_COUNTS[_number] + 1)]
    else:
        _entries = [str(_number)]
    _entries.extend(_LATER_LETTERED_ITEMS.get(_number, []))
    PROVISIONS[_number] = _entries


# Only mark a child as modeled by a parent when the parent's condition
# explicitly represents that child's elements. Mere mention in an outcome or
# limitation is not sufficient to claim executable coverage.
_MODELED_PARENT_CLAUSES = {
    "6(1)": ("a", "b"), "9(3)": ("a", "b", "c"),
    "10(1)": ("a", "b", "c"), "12": ("a", "b", "c", "d", "e"),
    "13(2)": ("a", "b", "c"), "14(1)": ("a", "b", "c", "d", "e"),
    "18(1)": ("a", "b", "c", "d", "e"),
    "30(1)": ("a", "b"), "30(2)": ("a", "b"),
    "33(2)": ("a", "b", "c"), "51": ("a", "b", "c"),
    "61(3)": ("a", "b"), "63(2)": ("a", "b", "c", "d", "e"),
    "64(1)": ("a", "b"), "79": ("a", "b"),
    "99": ("a", "b", "c", "d", "e"), "106": ("a", "b"),
    "118": ("a", "b", "c"), "119": ("a", "b", "c"),
    "134": ("a", "b", "c", "d", "e", "f", "g", "h"), "142": ("a", "b"),
    "162(2)": ("a", "b"),
}


# Umbrella wording is represented by separately executable children, not by a
# synthetic parent rule. This is a navigation classification, not completeness.
_STRUCTURAL_PARENTS = {
    "3(2)": ("3(2)(a)", "3(2)(b)"),
    "3(3)": ("3(3)(a)", "3(3)(b)"),
    "21(2)": ("21(2)(a)(i)", "21(2)(a)(ii)", "21(2)(b)"),
    "21(2)(a)": ("21(2)(a)(i)", "21(2)(a)(ii)"),
    "68": ("68(a)", "68(b)", "68(c)"),
    "109": ("109(a)", "109(b)", "109(c)"),
    "112(1)": ("112(1)(a)", "112(1)(b)"),
}
_DEFINITION_SECTIONS = {"1", "67", "87", "117"}


def provision_status(number, rule_ids, definition_check_ids=()):
    if number not in PROVISIONS:
        return {"status": "not_yet_indexed", "provisions": []}
    items = []
    for provision in PROVISIONS[number]:
        children = []
        if provision in rule_ids:
            ref, status = provision, "checklist"
        elif provision in _DEFINITION_SECTIONS:
            ref, status = None, ("definitions_partially_formalized" if definition_check_ids
                                 else "definitions_paraphrased_only")
        elif provision in _STRUCTURAL_PARENTS and all(child in rule_ids for child in _STRUCTURAL_PARENTS[provision]):
            ref, status = None, "structural_parent_with_child_checklists"
            children = list(_STRUCTURAL_PARENTS[provision])
        else:
            # A lettered element may be covered by its parent's combined
            # checklist; this is not a separately executable rule.
            parent = provision.rsplit("(", 1)[0] if "(" in provision else ""
            clause = provision[len(parent):]
            modeled = any(clause == f"({letter})" for letter in _MODELED_PARENT_CLAUSES.get(parent, ()))
            if parent in rule_ids and modeled:
                ref, status = parent, "included_in_parent_checklist"
            else:
                ref, status = None, "indexed_only"
        item = {"provision": provision, "status": status, "checklist": ref}
        if children:
            item["child_checklists"] = children
        if provision in _DEFINITION_SECTIONS and definition_check_ids:
            item["definition_checklists"] = list(definition_check_ids)
        items.append(item)
    return {"status": "unreviewed_partial_inventory", "provisions": items}
