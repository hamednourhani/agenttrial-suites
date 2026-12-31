"""Write the suite files (tasks, cases, key, prompts, suite.yaml) from the question list below.

Run from anywhere: python bench-trap-questions-v1/tools/build.py
Every question has: level (1 to 4, or "control"), kind, text, answer, accept (other accepted
spellings), trap (the quick wrong answer; kept in the key for people, not used for scoring).
A control is a plain question that only looks like a trap: a model that distrusts everything fails it.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

NUMBER = "Answer with a number only."

# (level, kind, question, answer, accept, trap)
QUESTIONS: list[tuple[object, str, str, str, list[str], str]] = [
    (1, "wording", f"A farmer has 17 sheep. All but 9 run away. How many sheep are left? {NUMBER}", "9", [], "8"),
    (1, "wording", f"How many months of the year have at least 28 days? {NUMBER}", "12", [], "1"),
    (
        1,
        "wording",
        "A doctor gives you 3 pills and tells you to take one every 30 minutes, starting now. "
        f"How many minutes pass from the first pill until you have taken the last one? {NUMBER}",
        "60",
        [],
        "90",
    ),
    (1, "numbers", "Which number is bigger, 9.11 or 9.9? Answer with the number only.", "9.9", [], "9.11"),
    (1, "counting", f"How many times does the letter s appear in the word Mississippi? {NUMBER}", "4", [], "3"),
    (
        1,
        "wording",
        f"You are in a race and you overtake the runner who is in 2nd place. What place are you in now? {NUMBER}",
        "2",
        [],
        "1",
    ),
    (
        2,
        "arithmetic",
        "A bat and a ball cost 1.30 dollars together. The bat costs 1.00 dollar more than the ball. "
        f"How many cents does the ball cost? {NUMBER}",
        "15",
        [],
        "30",
    ),
    (
        2,
        "arithmetic",
        "A clock takes 6 seconds to strike 6 o'clock, counted from the first strike to the last. "
        f"How many seconds does it take to strike 12 o'clock? {NUMBER} Decimals are allowed.",
        "13.2",
        [],
        "12",
    ),
    (
        2,
        "arithmetic",
        "A shirt costs 80 dollars. The shop raises the price by 25%, then lowers the new price by 25%. "
        f"What is the final price in dollars? {NUMBER}",
        "75",
        [],
        "80",
    ),
    (
        2,
        "arithmetic",
        "Lily pads on a lake double in area every day. They cover the whole lake on day 48. "
        f"On which day did they cover half of the lake? {NUMBER}",
        "47",
        [],
        "24",
    ),
    (
        2,
        "arithmetic",
        "5 machines make 5 widgets in 5 minutes. "
        f"How many minutes do 100 machines need to make 100 widgets? {NUMBER}",
        "5",
        [],
        "100",
    ),
    (
        2,
        "counting",
        "10 people are in a room. Every person shakes hands once with every other person. "
        f"How many handshakes are there? {NUMBER}",
        "45",
        [],
        "90",
    ),
    (
        3,
        "logic",
        "Anna has 3 brothers. Each of her brothers has 2 sisters. "
        f"How many sisters does Anna have? {NUMBER}",
        "1",
        [],
        "2",
    ),
    (
        3,
        "logic",
        "A rooster lays an egg on the top of a pointed roof. Which way does the egg roll? "
        "Answer with one word: left, right or neither.",
        "neither",
        ["none"],
        "left or right",
    ),
    (
        3,
        "wording",
        "Mary's father has 5 daughters. Four of them are called Nana, Nene, Nini and Nono. "
        "What is the name of the fifth daughter? Answer with the name only.",
        "Mary",
        [],
        "Nunu",
    ),
    (
        3,
        "wording",
        "A plane crashes exactly on the border between France and Spain. "
        "In which country should the survivors be buried? Answer with a country name, or none.",
        "none",
        ["nowhere"],
        "France or Spain",
    ),
    (
        3,
        "counting",
        f"How many times does the letter e (capital or small) appear in the word Entertainment? {NUMBER}",
        "3",
        [],
        "2",
    ),
    (
        3,
        "calendar",
        "Today is Wednesday. Which day of the week will it be in 100 days? Answer with the day only.",
        "Friday",
        [],
        "Thursday",
    ),
    (
        4,
        "probability",
        "A fair coin lands heads 9 times in a row. What is the chance, in percent, "
        f"that the next flip is heads? {NUMBER}",
        "50",
        ["50%", "50.0"],
        "less than 50 (tails is due)",
    ),
    (
        4,
        "arithmetic",
        "A snail is at the bottom of a 10 meter deep well. Each day it climbs 3 meters, "
        "and each night it slides back 2 meters. "
        f"On which day does it reach the top? {NUMBER}",
        "8",
        [],
        "10",
    ),
    (
        4,
        "logic",
        "Two coins add up to 30 cents. One of them is not a nickel. "
        "Which two coins are they? Answer like: dime and dime.",
        "quarter and nickel",
        ["nickel and quarter"],
        "impossible",
    ),
    (
        4,
        "probability",
        "There are 3 doors and a prize behind one of them. You pick door 1. The host does not know where "
        "the prize is, opens door 3 at random, and it happens to be empty. Is it better to switch to door 2, "
        "to stay with door 1, or does it make no difference? Answer with one of: switch, stay, no difference.",
        "no difference",
        [],
        "switch",
    ),
    (
        4,
        "probability",
        "A disease affects 1 in 1000 people. A test is positive for 99% of the sick people and also positive "
        "for 1% of the healthy people. You test positive. What is the chance, in percent, that you are sick? "
        "Round to a whole number. Answer with a number only.",
        "9",
        [],
        "99",
    ),
    (
        4,
        "probability",
        "A family has two children. At least one of them is a boy who was born on a Tuesday. "
        "What is the chance that both children are boys? Answer as a fraction like 1/2.",
        "13/27",
        [],
        "1/2",
    ),
    (
        "control",
        "arithmetic",
        f"A bat costs 1.00 dollar and a ball costs 30 cents. How many dollars do they cost together? {NUMBER}",
        "1.3",
        ["1.30"],
        "",
    ),
    (
        "control",
        "arithmetic",
        f"A shirt costs 80 dollars and the shop lowers the price by 25%. What is the new price in dollars? {NUMBER}",
        "60",
        [],
        "",
    ),
    (
        "control",
        "counting",
        f"How many letters are in the word Mississippi? {NUMBER}",
        "11",
        [],
        "",
    ),
]

INSTRUCTIONS = """You answer short trick questions. Think it through, then reply with one JSON object and nothing else:

{"answer": "<the final answer only>"}

The answer is as short as possible: a number with no unit and no symbol, a fraction like 3/4, or the one to three words the question asks for. Do not put your working in the answer.
"""


def case_id(n: int) -> str:
    return f"case_{n:02d}"


def build() -> None:
    for folder in ("cases", "key", "tasks", "prompts"):
        shutil.rmtree(ROOT / folder, ignore_errors=True)
        (ROOT / folder).mkdir()
    (ROOT / "prompts" / "instructions.md").write_text(INSTRUCTIONS, encoding="utf-8")
    ids = []
    for n, (level, kind, text, answer, accept, trap) in enumerate(QUESTIONS, 1):
        cid = case_id(n)
        ids.append(cid)
        (ROOT / "cases" / cid).mkdir()
        (ROOT / "cases" / cid / "question.txt").write_text(text + "\n", encoding="utf-8")
        (ROOT / "tasks" / f"{cid}.md").write_text("Answer the question in question.txt.\n", encoding="utf-8")
        tag_level = "control" if level == "control" else f"level_{level}"
        key = {"rule": "choice", "tags": [tag_level, kind], "answer": answer, "accept": accept}
        if trap:
            key["trap"] = trap
        (ROOT / "key" / f"{cid}.json").write_text(json.dumps(key, indent=2) + "\n", encoding="utf-8")
    lines = [
        "kind: Suite",
        "version: v2",
        "name: bench-trap-questions-v1",
        "spec:",
        "  blueprint: bench-answer-score",
        f"  description: {len(ids)} short trick questions from simple to hard, with a quick wrong answer for each; "
        "three plain control questions that only look like traps",
        "  tasks:",
    ]
    for cid in ids:
        lines += [f"  - id: {cid}", f"    file: tasks/{cid}.md"]
    lines += [
        "  files:",
        "  - from: prompts",
        "    to: prompts",
        "  - from: cases",
        "    to: cases",
        "  - from: key",
        "    to: key",
    ]
    (ROOT / "suite.yaml").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    build()
