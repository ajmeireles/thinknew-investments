import runpy
from pathlib import Path

checker = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'scripts/check_pr_acceptance.py'))
SECTIONS = checker['SECTIONS']
validate = checker['validate']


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


def test_sensitive_change_requires_review_declaration():
    assert validate(valid_body(), [".github/workflows/ci.yml"])


def test_sensitive_change_with_review_declaration():
    body = valid_body().replace("## Sensitive changes\n- Concrete example",
                                "## Sensitive changes\n- Review required: yes")
    assert validate(body, ["src/investment_ledger/fifo_events.py"]) == []


def test_non_sensitive_change():
    assert validate(valid_body(), ["frontend/src/styles.css"]) == []


def test_git_nul_separated_paths(tmp_path):
    path = tmp_path / "paths"
    path.write_bytes(bytes([0]).join([
        b"README.md", b"src/investment_ledger/fifo_events.py", b""
    ]))
    paths = checker["read_changed_paths"](path)
    assert paths == ["README.md", "src/investment_ledger/fifo_events.py"]
    assert validate(valid_body(), paths)


def test_git_rename_and_deletion_paths(tmp_path):
    import subprocess

    def git(*args):
        return subprocess.check_output(["git", "-C", str(tmp_path), *args])

    git("init", "-q")
    git("config", "user.email", "test@example.invalid")
    git("config", "user.name", "Synthetic test")
    for name in ("src/investment_ledger/out.py", "src/investment_ledger/delete.py",
                 "src/investment_ledger/old.py", "incoming.py"):
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(name)
    git("add", ".")
    git("commit", "-qm", "base")
    git("mv", "src/investment_ledger/out.py", "out.py")
    git("mv", "incoming.py", "src/investment_ledger/incoming.py")
    git("mv", "src/investment_ledger/old.py", "src/investment_ledger/new.py")
    git("rm", "src/investment_ledger/delete.py")
    path = tmp_path / "diff"
    path.write_bytes(git("diff", "--no-renames", "--name-only", "-z", "HEAD"))
    paths = checker["read_changed_paths"](path)
    assert set(checker["sensitive_paths"](paths)) == {
        "src/investment_ledger/out.py", "src/investment_ledger/delete.py",
        "src/investment_ledger/old.py", "src/investment_ledger/new.py",
        "src/investment_ledger/incoming.py",
    }
    assert validate(valid_body(), paths)
