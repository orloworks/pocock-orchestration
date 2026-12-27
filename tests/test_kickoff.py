"""The kickoff skill and its prompt guide keep the rules they were tested with."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KICKOFF = ROOT / "skills" / "kickoff" / "SKILL.md"
GUIDE = KICKOFF.with_name("GUIDE.md")


def section(text: str, heading: str) -> str:
    match = re.search(rf"(?ms)^## {re.escape(heading)}\n(.*?)(?=^## |\Z)", text)
    assert match, f"missing section: ## {heading}"
    return match.group(1)


def frontmatter() -> dict[str, str]:
    block = KICKOFF.read_text().split("---")[1]
    return dict(line.split(": ", 1) for line in block.strip().splitlines())


def test_kickoff_fires_only_when_the_user_asks() -> None:
    meta = frontmatter()
    assert meta["name"] == "kickoff"
    assert meta["disable-model-invocation"] == "true", "kickoff must cost no context until the user types it"
    for trigger in ("/kickoff", '"write a prompt"', '"audit this prompt"', '"unreasonable"'):
        assert trigger in meta["description"], f"the description must name the trigger {trigger}"


def test_kickoff_reads_the_guide_and_the_guide_ships_beside_it() -> None:
    assert "[GUIDE.md](GUIDE.md)" in KICKOFF.read_text(), "kickoff must point at the guide"
    assert GUIDE.is_file(), "the guide must sit in the skill's folder so an upload carries it"


def test_guide_lists_the_five_parts_in_order() -> None:
    parts = re.findall(r"(?m)^\d\. \*\*([^*]+?)\.?\*\*", section(GUIDE.read_text(), "The five parts"))
    assert parts == ["End state and reason", "Done check", "Evidence", "Known facts", "Limits"], parts


def test_guide_defines_each_term_once() -> None:
    terms = re.findall(r"(?m)^- \*\*([^*]+)\*\*:", section(GUIDE.read_text(), "Terms"))
    assert terms == ["Prompt", "Brief", "Reason", "Done check", "Good", "Evidence"], terms


def test_ambition_is_one_lever_offered_and_passed_down_unchanged() -> None:
    ambition = section(GUIDE.read_text(), "Ambition")
    levers = re.findall(r"(?m)^\| \*\*(\w+)\*\* \|", ambition)
    assert levers == ["Floor", "Conditions", "Arena", "Handicap", "Multiplier"], levers
    for rule in ("One lever per ask.", "Every limit of the original ask stays.",
                 "The harder version is offered and the person decides.",
                 "passes the person's bar down as it received it"):
        assert rule in ambition, f"Ambition must keep: {rule}"


def test_guide_holds_the_two_brief_rules() -> None:
    briefs = section(GUIDE.read_text(), "Briefs")
    assert "**Limits rule.**" in briefs and "one line per criterion" in briefs
    assert "return the question with the proof" in briefs
    assert "**Fact rule.**" in briefs and "copied it from its source in the same turn" in briefs


def test_model_notes_name_their_sources_and_the_day_they_were_checked() -> None:
    notes = section(GUIDE.read_text(), "Model notes")
    assert re.search(r"Checked on \d{4}-\d{2}-\d{2} against", notes), "each family's notes say when they were checked"
    assert notes.count("https://platform.claude.com/docs/") == 2, "the Claude notes link both Anthropic pages"


def test_kickoff_drafts_first_and_asks_at_most_three_questions() -> None:
    write = section(KICKOFF.read_text(), "Write")
    steps = re.findall(r"(?m)^\d\. \*\*([^*]+?)\.\*\*", write)
    assert steps == ["Draft", "Assumptions", "Questions", "Harder target"], steps
    assert "Ask at most three" in write
    assert "Then wait for the user." in write, "nothing runs before the user replies"


def test_only_go_starts_the_work() -> None:
    text = KICKOFF.read_text()
    assert 'the work starts on the user\'s "go"' in text
    replies = re.findall(r'(?m)^- \*\*"([^"]+)"', section(text, "The user's reply"))
    assert replies == ["go", "harder", "yes", "grill me"], replies


def test_audit_is_a_rewrite_and_at_most_five_lines() -> None:
    audit = section(KICKOFF.read_text(), "Audit")
    assert "at most five lines" in audit
    assert "The rewrite and those lines are the whole audit." in audit


def test_unattended_build_goes_to_the_charter() -> None:
    unattended = section(KICKOFF.read_text(), "Unattended work")
    assert "`/autopilot charter`" in unattended
    assert "the charter is that prompt" in section(GUIDE.read_text(), "Unattended runs")
