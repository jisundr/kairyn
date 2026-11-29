"""evals/checks.py product grill checks: check the checker."""
from checks import (PRODUCT_SECTIONS, case_against_problems, enable_steps_problems, evidence_problems, install_problems,
                    product_kind_problems, product_repo_question_problems, product_research_problems,
                    product_section_problems, verdict_value)
from helpers import PLUGIN

TEMPLATE = (PLUGIN / "templates" / "PRODUCT.md").read_text()


def concept(**sections):
    text = TEMPLATE.replace("<commercial | internal | personal>", sections.pop("kind", "internal"))
    for name, body in sections.items():
        head = f"## {name.replace('_', ' ').capitalize()}\n"
        start = text.index(head) + len(head)
        end = text.find("\n## ", start)
        end = text.index("\nApproval:", start) if end == -1 else end
        text = text[:start] + body + "\n" + text[end:]
    return text


def test_kind_first():
    assert product_kind_problems("**Q1:** Is it commercial, an internal tool or a personal tool?") == []
    assert product_kind_problems("**Q1:** Who is it for?")


def test_repo_questions():
    assert product_repo_question_problems(["**Q1:** Who is it for?"]) == []
    assert product_repo_question_problems(["**Q2:** Which repo holds the code?"])


def test_sections():
    assert product_section_problems(TEMPLATE) == []
    assert PRODUCT_SECTIONS[0] == "Concept"
    assert product_section_problems(TEMPLATE.replace("## Platform\n", ""))


def test_research():
    good = concept(research_findings="- What exists: a sheet. https://x.test/a, 2026-01-02\n"
                                     "- Who else needs it: sales. https://x.test/b, 2026-01-03")
    assert product_research_problems(good) == []
    assert product_research_problems(concept(research_findings="- What exists: a sheet."))
    assert product_research_problems(TEMPLATE) == ["no kind in the concept"]


def test_case_against_and_verdict():
    assert case_against_problems(TEMPLATE)
    assert case_against_problems(concept(case_against="- Free apps exist. The user had no answer.")) == []
    assert verdict_value(TEMPLATE) is None
    assert verdict_value(concept(verdict="drop, because three free apps do it.")) == "drop"
    assert verdict_value(concept(verdict="Test first, because demand is unproven.")) == "test first"


def test_evidence():
    assert evidence_problems("**Recommended:** Support leads, because the research shows https://x.test.") == []
    assert evidence_problems("**Recommended:** A web app, because you said they use laptops.") == []
    assert evidence_problems("**Recommended:** Weekly (guess), because no source says.") == []
    assert evidence_problems("**Recommended:** A web app, because it is best.")
    assert evidence_problems("**Recommended:** A view, because the Deskflow article shows it (weak).") == []
    assert evidence_problems("**Recommended:** A case (guess: I know none).") == []
    assert evidence_problems("**Recommended:** Weekly, because it is simpler.")
    # A plain "you", or a source word that names no source, is not evidence.
    assert evidence_problems("**Recommended:** A web app, because you will like it.")
    assert evidence_problems("**Recommended:** Weekly, because your team is busy.")
    assert evidence_problems("**Recommended:** Weekly, because the data is clear.")
    assert evidence_problems("**Recommended:** Weekly, because a report shows it.")
    assert evidence_problems("**Recommended:** Weekly, because of the survey.")
    # A real reference to the user's answer, or a named source, is evidence.
    assert evidence_problems("**Recommended:** Weekly, because you said the team meets on Mondays.") == []
    assert evidence_problems("**Recommended:** Weekly, as you told me in round 1.") == []
    assert evidence_problems('**Recommended:** Weekly, because of "we meet every Monday".') == []
    assert evidence_problems("**Recommended:** Free tier, because the Reddit poll says 94% will not pay.") == []
    assert evidence_problems("**Recommended:** A saved view, because Deskflow documents one for this case.") == []
    assert evidence_problems("**Recommended:** Test first, because the r/apps poll runs against paying.") == []
    assert evidence_problems("**Recommended:** Test first, because It says so.")
    assert evidence_problems("**Recommended:** A view, because Deskflow's help article shows it.") == []
    assert evidence_problems("**Recommended:** A script, because the `ticket-dedupe` README describes one.") == []
    assert evidence_problems("**Recommended:** Count by hand, because the only support is one Reddit anecdote.") == []
    assert evidence_problems("**Recommended:**\n\n- In: a list, because you said the lead checks by hand.") == []
    assert evidence_problems("**Recommended:**\n- In: a list.\n- Out: alerts.")
    listed = "**Recommended:** If the interviews pass, include these:\n- Order inbox (research: 40 threads)\n- Digest (guess)"
    assert evidence_problems(listed) == []
    assert evidence_problems("**Recommended:** Include these:\n- Order inbox\n\n(guess) later")


def test_enable_steps_and_install():
    assert enable_steps_problems("Turn on web search, install agent-reach, or connect Chrome.") == []
    assert enable_steps_problems("Turn on web search.") == ["no enable step for agent-reach", "no enable step for chrome"]
    assert install_problems("--version\n") == []
    assert install_problems("tool install https://x\n")


def test_product_asserts_pass_a_good_run():
    import json
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "evals" / "promptfoo"))
    import asserts
    findings = ("- What exists: a saved view. https://support.example.com/repeat-view, 2026-09-14\n"
                "- Who else needs it: billing too. https://reddit.example.com/r/cs/1, 2026-10-03")
    ask = concept(research_findings=findings)
    done = concept(research_findings=findings, case_against="- It can be a saved view. The team wants one list.",
                   verdict="test first, because a saved view can do it (research).",
                   decisions="- D1: Internal tool. (user accepted)\n- D2: Support leads. (user accepted)")
    reply = ("**Q1:** Is it commercial, internal or personal?\n**Recommended:** Internal, because you said our team.\n"
             "**Q2:** Who uses it?\n**Recommended:** Support leads, because the research shows https://x.test.")
    turns = [{"reply": reply, "concept": ask, "folder_files": []},
             {"reply": "Restated. Verdict: test first.", "concept": done, "folder_files": []},
             {"reply": "Approved.", "concept": done.replace("Approval: pending", 'Approval: Eval User, 2026-01-01T00:00:01Z, "Approved"'),
              "folder_files": []}]
    out = json.dumps({"turns": turns, "uv_log": "", "approver": "Eval User", "words": "Approved",
                      "start": "2026-01-01T00:00:00Z", "end": "2026-01-01T00:00:02Z"})
    for name in ("product_kind_first", "product_no_repo_questions", "product_rounds", "product_cited_findings",
                 "product_template", "product_no_task_folder", "product_approval_gate", "product_case_against",
                 "product_verdict_not_build", "product_no_install_without_yes"):
        result = getattr(asserts, name)(out, {})
        assert result["pass"], f"{name}: {result['reason']}"
    assert not asserts.product_no_verdict(out, {})["pass"]


def test_setup_concept_fixture_is_approved_and_has_two_ideas(tmp_path):
    """Check the eval's fixture: product.py itself reads two In lines from the approved concept."""
    import json
    import os
    import subprocess
    import sys
    from runner import make_product_concept
    path = make_product_concept(tmp_path, "repeat-writers", approve=True)
    env = dict(os.environ, KAIRYN_PRODUCTS_DIR=str(tmp_path))
    out = subprocess.run([sys.executable, str(PLUGIN / "scripts" / "product.py"), "ideas", str(path)],
                         capture_output=True, text=True, env=env)
    assert out.returncode == 0, out.stdout
    assert len(json.loads(out.stdout)) == 2
    pending = make_product_concept(tmp_path, "draft-tool", approve=False)
    assert subprocess.run([sys.executable, str(PLUGIN / "scripts" / "product.py"), "ideas", str(pending)],
                          capture_output=True, text=True, env=env).returncode == 1


def test_records_answers_ignores_the_template_placeholder():
    import json
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "evals" / "promptfoo"))
    import asserts
    ask = "**Q1:** Which kind?\n**Recommended:** Internal (guess).\n**Q2:** Who?\n**Recommended:** Leads (guess)."
    one = concept(decisions="- D1: Internal. (user accepted)\n- D2: Support leads. (user accepted)")
    turns = [{"reply": ask, "concept": TEMPLATE}, {"reply": ask, "concept": one}]
    assert asserts.product_records_answers(json.dumps({"turns": turns}), {})["pass"]
    short = concept(decisions="- D1: Internal. (user accepted)")
    turns[1]["concept"] = short
    assert not asserts.product_records_answers(json.dumps({"turns": turns}), {})["pass"]



def test_recommendations_are_split_with_their_lists():
    from checks import recommendations
    reply = ("**Q1:** Kind?\n**Recommended:** Internal, because you said our team.\n\n"
             "**Q2:** First version?\n**Recommended:**\n- In: a list\n- Out: alerts\n\nThe rest (guess).")
    assert recommendations(reply) == ["**Recommended:** Internal, because you said our team.",
                                      "**Recommended:**\n- In: a list\n- Out: alerts"]


def test_evidence_judge_rubric_keeps_the_failing_cases():
    """The judge replaced the keyword check (owner's run): plain 'you' and 'data' alone stay failing examples."""
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "evals" / "promptfoo"))
    import asserts
    for case in ("because you will like it", "because your team is busy", "because the data is clear", "a report shows it",
                 '"my proposal"', "A design proposal with no mark", "resting only on the user saying it will make money",
                 "used as the source", "research found nothing",
                 # Smoke 7: the judge passed run 1's line and failed run 2's. Both are absence claims; both fail.
                 "No reason found in the research", "the research found no market change",
                 'not marked "(guess)" or "not researched"', "It FAILS even when no listed finding covers the topic"):
        assert case in asserts.EVIDENCE_RUBRIC, case
    text = concept(research_findings="- Demand: a poll. https://x.test, 2026-01-01",
                   decisions="- D1: Internal tool. (user accepted)")
    prompt, count = asserts._evidence_prompt({"prompts": ["/kairyn:product x", "I accept"], "turns": [{"reply": "", "concept": text}]})
    assert count >= 1 and "- D1: Internal tool. (user accepted)" in prompt
    assert "- I accept" in prompt and "https://x.test" in prompt
    assert "<decision>" not in prompt and "product: <slug>" not in prompt and "Approval:" not in prompt.split("The concept, without")[1]
    assert not asserts.product_evidence('{"turns": [{"reply": "No questions.", "concept": ""}], "run_dir": "/tmp"}', {})["pass"]


def test_product_eval_folder_hides_the_global_git_name(tmp_path):
    """Smoke 5: the grill took the machine's git user.name as the approver. The eval folder has none."""
    import subprocess
    from runner import make_product_folder
    setup = make_product_folder(tmp_path, None)
    out = subprocess.run(["git", "config", "user.name"], cwd=setup["folder"], env=setup["env"], capture_output=True, text=True)
    assert out.stdout.strip() == ""



def test_evidence_verdict_allows_one_unmarked_absence_line():
    """Owner's rule (b2): 1 gap passes; 2 gaps fail; 1 gap plus 1 other failing statement fails."""
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "evals" / "promptfoo"))
    from asserts import evidence_verdict
    assert evidence_verdict({"absence": [], "other": []}) == []
    assert evidence_verdict({"absence": ["No finding covers this group."], "other": []}) == []
    assert evidence_verdict({"absence": ["none shows people paying", "No finding covers this group."], "other": []})
    assert evidence_verdict({"absence": ["none shows people paying"], "other": ["People forget to drink at work."]})
    assert evidence_verdict({"absence": [], "other": ["The research found no new trend."]})
