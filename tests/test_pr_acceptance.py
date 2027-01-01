from scripts.check_pr_acceptance import SECTIONS, validate


def valid_body():
    return "\n".join(f"## {name}\n- Concrete example" for name in SECTIONS)


def test_complete_metadata():
    assert validate(valid_body()) == []


def test_missing_metadata():
    assert len(validate("")) == len(SECTIONS)


def test_placeholder():
    assert validate(valid_body().replace(
        "## Functional outcome\n- Concrete example", "## Functional outcome\nTODO"
    ))


def test_duplicate_section():
    assert validate(valid_body() + "\n## Functional outcome\nAnother outcome")


def test_acceptance_requires_bullet():
    assert validate(valid_body().replace(
        "## Acceptance criteria\n- Concrete example",
        "## Acceptance criteria\nUnstructured text"
    ))
