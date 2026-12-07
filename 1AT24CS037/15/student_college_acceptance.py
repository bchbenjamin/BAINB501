"""
Student College Acceptance System — Forward and Backward Chaining
=================================================================

Interactive educational simulation of engineering-college eligibility using
a transparent rule base. Includes popular IITs, NITs, and Bengaluru colleges.

IMPORTANT:
The rank bands in this program are fictional demonstration thresholds. They
are not official cutoffs, predictions, or admission guarantees. Real admission
depends on course/branch, category, quota, seat matrix, counselling round,
choice filling, board criteria, and current official rules.

Dependencies:
    PySide6 (checked and installed at startup if missing)

Run:
    python student_college_acceptance.py
"""

from __future__ import annotations

import importlib.util
import subprocess
import sys


def ensure_pyside6() -> None:
    """Install PySide6 with the current Python executable if it is missing."""
    if importlib.util.find_spec("PySide6") is not None:
        return
    print("PySide6 is not installed. Installing it for this Python interpreter...")
    try:
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "--upgrade", "PySide6"]
        )
    except subprocess.CalledProcessError as exc:
        raise SystemExit(
            "Automatic PySide6 installation failed. Run:\n"
            f'  "{sys.executable}" -m pip install --upgrade PySide6'
        ) from exc


ensure_pyside6()

from dataclasses import dataclass
from typing import Any

from PySide6.QtCore import Qt, QPointF, QRectF
from PySide6.QtGui import (
    QBrush,
    QColor,
    QFont,
    QPainter,
    QPainterPath,
    QPen,
    QPolygonF,
)
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QDoubleSpinBox,
    QFormLayout,
    QFrame,
    QGraphicsScene,
    QGraphicsView,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QScrollArea,
    QSpinBox,
    QTabWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)


# ===========================================================================
# 1. COLLEGE CATALOGUE AND KNOWLEDGE BASE
# ===========================================================================

# All numeric rank thresholds below are simulated classroom values.
# They are intentionally broad and are NOT official closing ranks.
COLLEGES: tuple[dict[str, str], ...] = (
    # IITs — JEE Advanced + JoSAA
    {
        "key": "iit_bombay",
        "name": "IIT Bombay",
        "group": "IIT",
        "route": "JEE Advanced + JoSAA",
        "threshold": "JEE Advanced AIR ≤ 2,000 (sample)",
    },
    {
        "key": "iit_delhi",
        "name": "IIT Delhi",
        "group": "IIT",
        "route": "JEE Advanced + JoSAA",
        "threshold": "JEE Advanced AIR ≤ 3,500 (sample)",
    },
    {
        "key": "iit_madras",
        "name": "IIT Madras",
        "group": "IIT",
        "route": "JEE Advanced + JoSAA",
        "threshold": "JEE Advanced AIR ≤ 4,500 (sample)",
    },
    {
        "key": "iit_kanpur",
        "name": "IIT Kanpur",
        "group": "IIT",
        "route": "JEE Advanced + JoSAA",
        "threshold": "JEE Advanced AIR ≤ 6,000 (sample)",
    },
    {
        "key": "iit_kharagpur",
        "name": "IIT Kharagpur",
        "group": "IIT",
        "route": "JEE Advanced + JoSAA",
        "threshold": "JEE Advanced AIR ≤ 8,000 (sample)",
    },
    {
        "key": "iit_roorkee",
        "name": "IIT Roorkee",
        "group": "IIT",
        "route": "JEE Advanced + JoSAA",
        "threshold": "JEE Advanced AIR ≤ 7,000 (sample)",
    },
    {
        "key": "iit_guwahati",
        "name": "IIT Guwahati",
        "group": "IIT",
        "route": "JEE Advanced + JoSAA",
        "threshold": "JEE Advanced AIR ≤ 9,000 (sample)",
    },
    {
        "key": "iit_hyderabad",
        "name": "IIT Hyderabad",
        "group": "IIT",
        "route": "JEE Advanced + JoSAA",
        "threshold": "JEE Advanced AIR ≤ 5,500 (sample)",
    },

    # NITs — JEE Main + JoSAA / CSAB
    {
        "key": "nit_trichy",
        "name": "NIT Tiruchirappalli",
        "group": "NIT",
        "route": "JEE Main + JoSAA / CSAB",
        "threshold": "JEE Main AIR ≤ 15,000 (sample)",
    },
    {
        "key": "nitk_surathkal",
        "name": "NITK Surathkal",
        "group": "NIT",
        "route": "JEE Main + JoSAA / CSAB",
        "threshold": "JEE Main AIR ≤ 18,000 (sample)",
    },
    {
        "key": "nit_warangal",
        "name": "NIT Warangal",
        "group": "NIT",
        "route": "JEE Main + JoSAA / CSAB",
        "threshold": "JEE Main AIR ≤ 22,000 (sample)",
    },
    {
        "key": "nit_calicut",
        "name": "NIT Calicut",
        "group": "NIT",
        "route": "JEE Main + JoSAA / CSAB",
        "threshold": "JEE Main AIR ≤ 30,000 (sample)",
    },
    {
        "key": "nit_rourkela",
        "name": "NIT Rourkela",
        "group": "NIT",
        "route": "JEE Main + JoSAA / CSAB",
        "threshold": "JEE Main AIR ≤ 35,000 (sample)",
    },

    # Bengaluru colleges — KCET / COMEDK / JEE Main routes
    {
        "key": "rvce",
        "name": "R.V. College of Engineering (RVCE), Bengaluru",
        "group": "Bengaluru",
        "route": "KCET / COMEDK",
        "threshold": "KCET ≤ 3,500 OR COMEDK ≤ 2,000 (sample)",
    },
    {
        "key": "bmsce",
        "name": "B.M.S. College of Engineering (BMSCE), Bengaluru",
        "group": "Bengaluru",
        "route": "KCET / COMEDK",
        "threshold": "KCET ≤ 12,000 OR COMEDK ≤ 6,000 (sample)",
    },
    {
        "key": "msrit",
        "name": "Ramaiah Institute of Technology (MSRIT), Bengaluru",
        "group": "Bengaluru",
        "route": "KCET / COMEDK",
        "threshold": "KCET ≤ 15,000 OR COMEDK ≤ 8,000 (sample)",
    },
    {
        "key": "pes",
        "name": "PES University, Bengaluru",
        "group": "Bengaluru",
        "route": "KCET / JEE Main",
        "threshold": "KCET ≤ 8,000 OR JEE Main percentile ≥ 95 (sample)",
    },
    {
        "key": "iiit_bangalore",
        "name": "IIIT Bangalore",
        "group": "Bengaluru",
        "route": "JEE Main",
        "threshold": "JEE Main percentile ≥ 98.5 (sample)",
    },
)

COLLEGE_LABELS = {college["key"]: college["name"] for college in COLLEGES}

FACT_LABELS: dict[str, str] = {
    "pcm_45plus": "Class XII PCM aggregate ≥ 45%",
    "pcm_60plus": "Class XII PCM aggregate ≥ 60%",
    "pcm_75plus": "Class XII PCM aggregate ≥ 75%",
    "board_top20": "Class XII result in board's top 20 percentile",
    "board_eligibility": "Class XII board eligibility condition met",
    "jee_advanced_qualified": "JEE Advanced qualification confirmed",
    "jee_main_percentile_95": "JEE Main percentile ≥ 95",
    "jee_main_percentile_985": "JEE Main percentile ≥ 98.5",
}

# The rank facts are generated below from the same thresholds used by college
# rules. Their labels are also displayed in the inference graph.
RANK_FACT_LABELS: dict[str, str] = {}
RULES: list["Rule"] = []


@dataclass(frozen=True)
class Rule:
    rule_id: str
    premises: tuple[str, ...]
    conclusion: str
    explanation: str


def rank_fact_name(exam: str, ceiling: int) -> str:
    return f"{exam}_rank_upto_{ceiling}"


def add_rank_fact(exam: str, ceiling: int, label: str) -> str:
    key = rank_fact_name(exam, ceiling)
    RANK_FACT_LABELS[key] = label
    return key


# Register all rank predicates used in the rule base.
for college in COLLEGES:
    key = college["key"]
    if college["group"] == "IIT":
        adv_ceiling = {
            "iit_bombay": 2000,
            "iit_delhi": 3500,
            "iit_madras": 4500,
            "iit_kanpur": 6000,
            "iit_kharagpur": 8000,
            "iit_roorkee": 7000,
            "iit_guwahati": 9000,
            "iit_hyderabad": 5500,
        }[key]
        add_rank_fact(
            "jee_advanced",
            adv_ceiling,
            f"JEE Advanced AIR ≤ {adv_ceiling}",
        )
    elif college["group"] == "NIT":
        main_ceiling = {
            "nit_trichy": 15000,
            "nitk_surathkal": 18000,
            "nit_warangal": 22000,
            "nit_calicut": 30000,
            "nit_rourkela": 35000,
        }[key]
        add_rank_fact(
            "jee_main",
            main_ceiling,
            f"JEE Main AIR ≤ {main_ceiling}",
        )
    elif key in {"rvce", "bmsce", "msrit"}:
        kcet_ceiling = {
            "rvce": 3500,
            "bmsce": 12000,
            "msrit": 15000,
        }[key]
        comedk_ceiling = {
            "rvce": 2000,
            "bmsce": 6000,
            "msrit": 8000,
        }[key]
        add_rank_fact("kcet", kcet_ceiling, f"KCET rank ≤ {kcet_ceiling}")
        add_rank_fact(
            "comedk", comedk_ceiling, f"COMEDK rank ≤ {comedk_ceiling}"
        )
    elif key == "pes":
        add_rank_fact("kcet", 8000, "KCET rank ≤ 8,000")


def pretty(fact: str) -> str:
    """Return a readable label for an internal fact or college predicate."""
    if fact in FACT_LABELS:
        return FACT_LABELS[fact]
    if fact in RANK_FACT_LABELS:
        return RANK_FACT_LABELS[fact]
    if fact in COLLEGE_LABELS:
        return COLLEGE_LABELS[fact]
    return fact.replace("_", " ").title()


def build_knowledge_base() -> tuple[Rule, ...]:
    rules: list[Rule] = [
        Rule(
            "R1",
            ("pcm_75plus",),
            "board_eligibility",
            "Class XII PCM aggregate of at least 75% satisfies this simplified "
            "board-performance route.",
        ),
        Rule(
            "R2",
            ("board_top20",),
            "board_eligibility",
            "Being within the board's top 20 percentile satisfies the "
            "alternative simplified board-performance route.",
        ),
    ]

    counter = 3

    def add_rule(premises: tuple[str, ...], conclusion: str, explanation: str) -> None:
        nonlocal counter
        rules.append(
            Rule(f"R{counter}", premises, conclusion, explanation)
        )
        counter += 1

    # IIT rules: board eligibility + JEE Advanced qualification + simulated
    # institution-specific JEE Advanced AIR band.
    adv_ceiling_by_key = {
        "iit_bombay": 2000,
        "iit_delhi": 3500,
        "iit_madras": 4500,
        "iit_kanpur": 6000,
        "iit_kharagpur": 8000,
        "iit_roorkee": 7000,
        "iit_guwahati": 9000,
        "iit_hyderabad": 5500,
    }
    for college in COLLEGES:
        if college["group"] != "IIT":
            continue
        ceiling = adv_ceiling_by_key[college["key"]]
        rank_fact = rank_fact_name("jee_advanced", ceiling)
        add_rule(
            ("board_eligibility", "jee_advanced_qualified", rank_fact),
            college["key"],
            f"{college['name']}: simplified board eligibility, JEE Advanced "
            f"qualification, and simulated JEE Advanced AIR ≤ {ceiling}.",
        )

    # NIT rules: board eligibility + institution-specific sample JEE Main AIR.
    main_ceiling_by_key = {
        "nit_trichy": 15000,
        "nitk_surathkal": 18000,
        "nit_warangal": 22000,
        "nit_calicut": 30000,
        "nit_rourkela": 35000,
    }
    for college in COLLEGES:
        if college["group"] != "NIT":
            continue
        ceiling = main_ceiling_by_key[college["key"]]
        rank_fact = rank_fact_name("jee_main", ceiling)
        add_rule(
            ("board_eligibility", rank_fact),
            college["key"],
            f"{college['name']}: simplified board eligibility and "
            f"simulated JEE Main AIR ≤ {ceiling}.",
        )

    # Bengaluru engineering colleges: a 45% sample academic gate and
    # alternative KCET / COMEDK rank pathways.
    local_rules = {
        "rvce": (3500, 2000),
        "bmsce": (12000, 6000),
        "msrit": (15000, 8000),
    }
    for college in COLLEGES:
        key = college["key"]
        if key not in local_rules:
            continue
        kcet_ceiling, comedk_ceiling = local_rules[key]
        add_rule(
            ("pcm_45plus", rank_fact_name("kcet", kcet_ceiling)),
            key,
            f"{college['name']}: simplified PCM eligibility and "
            f"KCET rank ≤ {kcet_ceiling}.",
        )
        add_rule(
            ("pcm_45plus", rank_fact_name("comedk", comedk_ceiling)),
            key,
            f"{college['name']}: simplified PCM eligibility and "
            f"COMEDK rank ≤ {comedk_ceiling}.",
        )

    # PES University: official application route includes KCET / JEE Main;
    # the thresholds below are merely example screening bands.
    add_rule(
        ("pcm_60plus", rank_fact_name("kcet", 8000)),
        "pes",
        "PES University: simplified PCM eligibility and simulated KCET rank ≤ 8,000.",
    )
    add_rule(
        ("pcm_60plus", "jee_main_percentile_95"),
        "pes",
        "PES University: simplified PCM eligibility and simulated JEE Main "
        "percentile ≥ 95.",
    )

    # IIIT Bangalore uses a JEE Main-based admission mode. A score threshold
    # is included only to make the classroom rule model executable.
    add_rule(
        ("pcm_60plus", "jee_main_percentile_985"),
        "iiit_bangalore",
        "IIIT Bangalore: simplified PCM eligibility and simulated JEE Main "
        "percentile ≥ 98.5.",
    )

    return tuple(rules)


RULES = build_knowledge_base()
RULES_BY_CONCLUSION: dict[str, list[Rule]] = {}
for _rule in RULES:
    RULES_BY_CONCLUSION.setdefault(_rule.conclusion, []).append(_rule)

FACT_LABELS.update(RANK_FACT_LABELS)


# ===========================================================================
# 2. INPUT FACT CREATION AND INFERENCE ENGINES
# ===========================================================================

def build_initial_facts(
    pcm_percentage: float,
    board_top20: bool,
    jee_main_rank: int,
    jee_main_percentile: float,
    jee_advanced_qualified: bool,
    jee_advanced_rank: int,
    kcet_rank: int,
    comedk_rank: int,
) -> set[str]:
    """Convert student marks and entrance scores into facts in working memory."""
    facts: set[str] = set()

    if pcm_percentage >= 45:
        facts.add("pcm_45plus")
    if pcm_percentage >= 60:
        facts.add("pcm_60plus")
    if pcm_percentage >= 75:
        facts.add("pcm_75plus")
    if board_top20:
        facts.add("board_top20")

    if jee_main_percentile >= 95:
        facts.add("jee_main_percentile_95")
    if jee_main_percentile >= 98.5:
        facts.add("jee_main_percentile_985")

    if jee_advanced_qualified:
        facts.add("jee_advanced_qualified")

    if 0 < jee_main_rank <= 10_000_000:
        for college in COLLEGES:
            if college["group"] == "NIT":
                ceiling = {
                    "nit_trichy": 15000,
                    "nitk_surathkal": 18000,
                    "nit_warangal": 22000,
                    "nit_calicut": 30000,
                    "nit_rourkela": 35000,
                }[college["key"]]
                if jee_main_rank <= ceiling:
                    facts.add(rank_fact_name("jee_main", ceiling))

    if jee_advanced_qualified and 0 < jee_advanced_rank <= 300_000:
        for college in COLLEGES:
            if college["group"] == "IIT":
                ceiling = {
                    "iit_bombay": 2000,
                    "iit_delhi": 3500,
                    "iit_madras": 4500,
                    "iit_kanpur": 6000,
                    "iit_kharagpur": 8000,
                    "iit_roorkee": 7000,
                    "iit_guwahati": 9000,
                    "iit_hyderabad": 5500,
                }[college["key"]]
                if jee_advanced_rank <= ceiling:
                    facts.add(rank_fact_name("jee_advanced", ceiling))

    if 0 < kcet_rank <= 1_000_000:
        for ceiling in (3500, 8000, 12000, 15000):
            if kcet_rank <= ceiling:
                facts.add(rank_fact_name("kcet", ceiling))

    if 0 < comedk_rank <= 1_000_000:
        for ceiling in (2000, 6000, 8000):
            if comedk_rank <= ceiling:
                facts.add(rank_fact_name("comedk", ceiling))

    return facts


def forward_chain(
    initial_facts: set[str],
) -> tuple[list[dict[str, Any]], set[str], dict[str, int]]:
    """Apply every rule whose premises are all known until a fixed point."""
    known = set(initial_facts)
    levels = {fact: 0 for fact in initial_facts}
    steps: list[dict[str, Any]] = []

    changed = True
    while changed:
        changed = False
        for rule in RULES:
            if rule.conclusion in known:
                continue
            if all(premise in known for premise in rule.premises):
                level = max(levels.get(p, 0) for p in rule.premises) + 1
                known.add(rule.conclusion)
                levels[rule.conclusion] = level
                steps.append(
                    {"rule": rule, "fact": rule.conclusion, "level": level}
                )
                changed = True

    return steps, known, levels


def backward_chain(
    target: str,
    initial_facts: set[str],
) -> tuple[dict[str, Any], list[dict[str, str]]]:
    """Create a depth-first AND–OR proof tree for one selected college goal."""
    events: list[dict[str, str]] = []
    counter = 0

    def new_id() -> str:
        nonlocal counter
        counter += 1
        return f"n{counter}"

    def prove(goal: str, stack: tuple[str, ...] = ()) -> dict[str, Any]:
        node: dict[str, Any] = {
            "id": new_id(),
            "kind": "goal",
            "key": goal,
            "label": pretty(goal),
            "status": False,
            "children": [],
        }
        events.append(
            {"node_id": node["id"], "message": f"GOAL: Prove {pretty(goal)}."}
        )

        if goal in initial_facts:
            node["kind"] = "fact"
            node["status"] = True
            events.append(
                {
                    "node_id": node["id"],
                    "message": f"FACT FOUND: {pretty(goal)} is in working memory.",
                }
            )
            return node

        if goal in stack:
            events.append(
                {
                    "node_id": node["id"],
                    "message": f"STOP: Cycle detected while proving {pretty(goal)}.",
                }
            )
            return node

        supporting_rules = RULES_BY_CONCLUSION.get(goal, [])
        if not supporting_rules:
            events.append(
                {
                    "node_id": node["id"],
                    "message": f"FAIL: No fact or rule can prove {pretty(goal)}.",
                }
            )
            return node

        next_stack = stack + (goal,)
        for rule in supporting_rules:
            rule_node = {
                "id": new_id(),
                "kind": "rule",
                "key": rule.rule_id,
                "label": f"{rule.rule_id}  |  AND",
                "detail": " AND ".join(pretty(p) for p in rule.premises),
                "status": False,
                "children": [],
            }
            node["children"].append(rule_node)
            events.append(
                {
                    "node_id": rule_node["id"],
                    "message": (
                        f"TRY {rule.rule_id}: "
                        f"{' AND '.join(pretty(p) for p in rule.premises)} "
                        f"-> {pretty(rule.conclusion)}."
                    ),
                }
            )

            for premise in rule.premises:
                rule_node["children"].append(prove(premise, next_stack))

            rule_node["status"] = all(
                child["status"] for child in rule_node["children"]
            )
            events.append(
                {
                    "node_id": rule_node["id"],
                    "message": (
                        f"{'SUCCESS' if rule_node['status'] else 'FAILURE'}: "
                        f"Rule {rule.rule_id} "
                        f"{'has all premises proved' if rule_node['status'] else 'has an unproved premise'}."
                    ),
                }
            )

        node["status"] = any(child["status"] for child in node["children"])
        events.append(
            {
                "node_id": node["id"],
                "message": (
                    f"RESULT: {pretty(goal)} is "
                    f"{'PROVED' if node['status'] else 'NOT PROVED'}."
                ),
            }
        )
        return node

    return prove(target), events


# ===========================================================================
# 3. DIAGRAM RENDERING
# ===========================================================================

COLORS = {
    "canvas": QColor("#F4F7FB"),
    "text": QColor("#172B4D"),
    "muted": QColor("#667A91"),
    "fact": QColor("#E7EEF7"),
    "fact_border": QColor("#7890AE"),
    "true": QColor("#DDF4E7"),
    "true_border": QColor("#27966B"),
    "false": QColor("#FBE8E7"),
    "false_border": QColor("#C65B56"),
    "rule": QColor("#FFF1D6"),
    "rule_border": QColor("#C48A28"),
    "focus": QColor("#DCEBFF"),
    "focus_border": QColor("#2877D5"),
    "edge": QColor("#8293A8"),
}


def diagram_node_size(node: dict[str, Any]) -> tuple[float, float]:
    return (230.0, 88.0) if node.get("kind") == "rule" else (220.0, 72.0)


def draw_arrow(
    scene: QGraphicsScene,
    start: QPointF,
    end: QPointF,
    start_size: tuple[float, float],
    end_size: tuple[float, float],
    label: str = "",
) -> None:
    """Draw a line connector with an arrow head between two diagram nodes."""
    dx = end.x() - start.x()
    dy = end.y() - start.y()
    distance = max((dx * dx + dy * dy) ** 0.5, 1.0)
    ux, uy = dx / distance, dy / distance

    def border_offset(half_width: float, half_height: float) -> float:
        options = []
        if abs(ux) > 1e-8:
            options.append(half_width / abs(ux))
        if abs(uy) > 1e-8:
            options.append(half_height / abs(uy))
        return min(options) if options else 0.0

    start_offset = border_offset(start_size[0] / 2, start_size[1] / 2)
    end_offset = border_offset(end_size[0] / 2, end_size[1] / 2) + 5.0
    p1 = QPointF(start.x() + ux * start_offset, start.y() + uy * start_offset)
    p2 = QPointF(end.x() - ux * end_offset, end.y() - uy * end_offset)

    scene.addLine(p1.x(), p1.y(), p2.x(), p2.y(), QPen(COLORS["edge"], 2.0))

    arrow_length = 10.0
    arrow_width = 5.0
    base = QPointF(p2.x() - ux * arrow_length, p2.y() - uy * arrow_length)
    perp = QPointF(-uy * arrow_width, ux * arrow_width)
    triangle = QPolygonF(
        [
            p2,
            QPointF(base.x() + perp.x(), base.y() + perp.y()),
            QPointF(base.x() - perp.x(), base.y() - perp.y()),
        ]
    )
    scene.addPolygon(
        triangle,
        QPen(COLORS["edge"], 1.0),
        QBrush(COLORS["edge"]),
    )

    if label:
        midpoint = QPointF((p1.x() + p2.x()) / 2, (p1.y() + p2.y()) / 2)
        item = scene.addText(label, QFont("Segoe UI", 8, QFont.Weight.Bold))
        item.setDefaultTextColor(COLORS["muted"])
        item.setPos(midpoint.x() + 4, midpoint.y() - 15)


def draw_node(
    scene: QGraphicsScene,
    node: dict[str, Any],
    centre: QPointF,
    focus_id: str | None = None,
    force_kind: str | None = None,
) -> None:
    """Render a rounded rectangle via QPainterPath."""
    width, height = diagram_node_size(node)
    rect = QRectF(
        centre.x() - width / 2,
        centre.y() - height / 2,
        width,
        height,
    )

    if node.get("id") == focus_id:
        fill, border, border_width = (
            COLORS["focus"], COLORS["focus_border"], 3.2
        )
    elif force_kind == "rule" or node.get("kind") == "rule":
        fill, border, border_width = (
            COLORS["rule"], COLORS["rule_border"], 2.0
        )
    elif node.get("status") is True or force_kind == "derived":
        fill, border, border_width = (
            COLORS["true"], COLORS["true_border"], 2.2
        )
    elif node.get("status") is False:
        fill, border, border_width = (
            COLORS["false"], COLORS["false_border"], 1.8
        )
    else:
        fill, border, border_width = (
            COLORS["fact"], COLORS["fact_border"], 1.7
        )

    path = QPainterPath()
    path.addRoundedRect(rect, 12.0, 12.0)
    scene.addPath(path, QPen(border, border_width), QBrush(fill))

    label = node.get("label", "")
    detail = node.get("detail", "")
    if node.get("kind") == "goal":
        text = f"{label}\n{'PROVED' if node.get('status') else 'NOT PROVED'}"
    elif detail:
        text = f"{label}\n{detail}"
    else:
        text = label

    text_item = scene.addText(text, QFont("Segoe UI", 9, QFont.Weight.DemiBold))
    text_item.setDefaultTextColor(COLORS["text"])
    text_item.setTextWidth(width - 20)
    bounds = text_item.boundingRect()
    text_item.setPos(
        rect.center().x() - bounds.width() / 2,
        rect.center().y() - bounds.height() / 2,
    )


class DiagramView(QGraphicsView):
    """Pannable and zoomable canvas for the inference diagrams."""

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        self.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)
        self.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
        self.setBackgroundBrush(QBrush(COLORS["canvas"]))
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.zoom = 1.0

    def wheelEvent(self, event) -> None:  # noqa: N802 - Qt callback
        factor = 1.12 if event.angleDelta().y() > 0 else 1 / 1.12
        updated = self.zoom * factor
        if 0.35 <= updated <= 3.0:
            self.zoom = updated
            self.scale(factor, factor)
        event.accept()

    def reset_view(self) -> None:
        self.resetTransform()
        self.zoom = 1.0
        rect = self.scene().sceneRect()
        if not rect.isNull():
            self.fitInView(rect, Qt.AspectRatioMode.KeepAspectRatio)


# ===========================================================================
# 4. MAIN APPLICATION
# ===========================================================================

class StudentCollegeApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Student College Acceptance System | Forward & Backward Chaining")
        self.resize(1320, 900)
        self.setMinimumSize(820, 680)

        self.forward_steps: list[dict[str, Any]] = []
        self.forward_known: set[str] = set()
        self.forward_levels: dict[str, int] = {}
        self.forward_cursor = 0

        self.backward_root: dict[str, Any] | None = None
        self.backward_events: list[dict[str, str]] = []
        self.backward_cursor = 0
        self.backward_target = "iit_bombay"

        self._build_ui()
        self._load_preset("Bengaluru applicant", rebuild=False)
        self._rebuild()

    # ------------------------------------------------------------------
    # Build a tab-based interface so narrow window widths do not crush
    # the controls and inference graph into one another.
    # ------------------------------------------------------------------

    def _build_ui(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(16, 14, 16, 14)
        root.setSpacing(10)

        header = QHBoxLayout()
        title_box = QVBoxLayout()
        title = QLabel("STUDENT COLLEGE ACCEPTANCE SYSTEM")
        title.setObjectName("AppTitle")
        subtitle = QLabel(
            "Engineering admissions knowledge base  •  Forward chaining  •  Backward chaining"
        )
        subtitle.setObjectName("AppSubtitle")
        title_box.addWidget(title)
        title_box.addWidget(subtitle)
        header.addLayout(title_box)
        header.addStretch()
        self.mode_badge = QLabel("FORWARD INFERENCE")
        self.mode_badge.setObjectName("ModeBadge")
        header.addWidget(self.mode_badge, alignment=Qt.AlignmentFlag.AlignVCenter)
        root.addLayout(header)

        action_bar = QHBoxLayout()
        self.run_button = QPushButton("Run all")
        self.run_button.setObjectName("PrimaryButton")
        self.run_button.clicked.connect(self._run_all)
        self.step_button = QPushButton("Next step  →")
        self.step_button.setObjectName("SecondaryButton")
        self.step_button.clicked.connect(self._next_step)
        self.reset_button = QPushButton("Reset steps")
        self.reset_button.setObjectName("QuietButton")
        self.reset_button.clicked.connect(self._reset_steps)
        action_bar.addWidget(self.run_button)
        action_bar.addWidget(self.step_button)
        action_bar.addWidget(self.reset_button)
        action_bar.addStretch()
        self.status_label = QLabel("Ready")
        self.status_label.setObjectName("Status")
        action_bar.addWidget(self.status_label)
        root.addLayout(action_bar)

        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(True)
        root.addWidget(self.tabs, 1)

        self._build_profile_tab()
        self._build_diagram_tab()
        self._build_results_tab()

        note = QLabel(
            "Educational simulation only. All rank bands are illustrative, not official admission cutoffs or guarantees."
        )
        note.setWordWrap(True)
        note.setObjectName("SafetyNote")
        root.addWidget(note)

        self.statusBar().showMessage(
            "Tip: use the mouse wheel to zoom the diagram and drag to pan."
        )
        self._apply_styles()

    def _build_profile_tab(self) -> None:
        page = QWidget()
        outer = QVBoxLayout(page)
        outer.setContentsMargins(4, 6, 4, 4)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(12)

        intro = QLabel(
            "Enter the student's Class XII marks and entrance-exam results. "
            "Ranks are All India / exam ranks as applicable. Enter 0 when an exam "
            "was not attempted or a rank is unavailable."
        )
        intro.setWordWrap(True)
        intro.setObjectName("Intro")
        layout.addWidget(intro)

        academic_group = QGroupBox("1  |  Class XII academic record")
        academic_form = QFormLayout(academic_group)
        self.pcm_spin = QDoubleSpinBox()
        self.pcm_spin.setRange(0, 100)
        self.pcm_spin.setDecimals(2)
        self.pcm_spin.setSingleStep(0.5)
        self.pcm_spin.setSuffix(" %")
        self.pcm_spin.setValue(85)
        self.pcm_spin.valueChanged.connect(self._inputs_changed)
        academic_form.addRow("Physics + Chemistry + Mathematics aggregate", self.pcm_spin)

        self.top20_check = QCheckBox(
            "Class XII result is within the board's top 20 percentile"
        )
        self.top20_check.stateChanged.connect(self._inputs_changed)
        academic_form.addRow("", self.top20_check)
        layout.addWidget(academic_group)

        exam_group = QGroupBox("2  |  Entrance examination results")
        exam_form = QFormLayout(exam_group)

        self.main_rank_spin = QSpinBox()
        self.main_rank_spin.setRange(0, 10_000_000)
        self.main_rank_spin.setSingleStep(100)
        self.main_rank_spin.setSpecialValueText("Not entered (0)")
        self.main_rank_spin.valueChanged.connect(self._inputs_changed)
        exam_form.addRow("JEE Main All India Rank (AIR)", self.main_rank_spin)

        self.main_percentile_spin = QDoubleSpinBox()
        self.main_percentile_spin.setRange(0, 100)
        self.main_percentile_spin.setDecimals(4)
        self.main_percentile_spin.setSingleStep(0.1)
        self.main_percentile_spin.setSuffix(" percentile")
        self.main_percentile_spin.valueChanged.connect(self._inputs_changed)
        exam_form.addRow("JEE Main percentile", self.main_percentile_spin)

        self.advanced_check = QCheckBox("Qualified JEE Advanced")
        self.advanced_check.stateChanged.connect(self._inputs_changed)
        exam_form.addRow("", self.advanced_check)

        self.advanced_rank_spin = QSpinBox()
        self.advanced_rank_spin.setRange(0, 300_000)
        self.advanced_rank_spin.setSingleStep(50)
        self.advanced_rank_spin.setSpecialValueText("Not entered (0)")
        self.advanced_rank_spin.valueChanged.connect(self._inputs_changed)
        exam_form.addRow("JEE Advanced rank", self.advanced_rank_spin)

        self.kcet_rank_spin = QSpinBox()
        self.kcet_rank_spin.setRange(0, 1_000_000)
        self.kcet_rank_spin.setSingleStep(100)
        self.kcet_rank_spin.setSpecialValueText("Not entered (0)")
        self.kcet_rank_spin.valueChanged.connect(self._inputs_changed)
        exam_form.addRow("KCET rank", self.kcet_rank_spin)

        self.comedk_rank_spin = QSpinBox()
        self.comedk_rank_spin.setRange(0, 1_000_000)
        self.comedk_rank_spin.setSingleStep(100)
        self.comedk_rank_spin.setSpecialValueText("Not entered (0)")
        self.comedk_rank_spin.valueChanged.connect(self._inputs_changed)
        exam_form.addRow("COMEDK rank", self.comedk_rank_spin)
        layout.addWidget(exam_group)

        preset_group = QGroupBox("Quick student profiles")
        preset_grid = QGridLayout(preset_group)
        presets = [
            "Strong IIT profile",
            "NIT profile",
            "Bengaluru applicant",
            "No match example",
        ]
        for index, preset_name in enumerate(presets):
            button = QPushButton(preset_name)
            button.setObjectName("PresetButton")
            button.clicked.connect(
                lambda checked=False, selected=preset_name: self._load_preset(selected)
            )
            preset_grid.addWidget(button, index // 2, index % 2)
        layout.addWidget(preset_group)

        mode_group = QGroupBox("3  |  Inference strategy")
        mode_form = QFormLayout(mode_group)
        self.mode_combo = QComboBox()
        self.mode_combo.addItems(["Forward chaining", "Backward chaining"])
        self.mode_combo.currentIndexChanged.connect(self._mode_changed)
        mode_form.addRow("Reasoning direction", self.mode_combo)

        self.target_combo = QComboBox()
        for college in COLLEGES:
            self.target_combo.addItem(college["name"], college["key"])
        self.target_combo.currentIndexChanged.connect(self._target_changed)
        mode_form.addRow("Backward-chaining college goal", self.target_combo)
        layout.addWidget(mode_group)

        layout.addStretch()
        scroll.setWidget(content)
        outer.addWidget(scroll)
        self.tabs.addTab(page, "Student Profile")

    def _build_diagram_tab(self) -> None:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(4, 6, 4, 4)

        header = QHBoxLayout()
        self.diagram_title = QLabel("Forward-chaining derivation graph")
        self.diagram_title.setObjectName("SectionTitle")
        header.addWidget(self.diagram_title)
        header.addStretch()
        layout.addLayout(header)

        self.scene = QGraphicsScene(self)
        self.diagram = DiagramView()
        self.diagram.setScene(self.scene)
        layout.addWidget(self.diagram, 1)

        legend = QLabel(
            "Green = known / inferred fact     Amber = rule     "
            "Blue = current proof step     Red = unproved goal"
        )
        legend.setObjectName("Legend")
        layout.addWidget(legend)

        self.tabs.addTab(page, "Inference Diagram")

    def _build_results_tab(self) -> None:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(4, 6, 4, 4)
        layout.setSpacing(10)

        trace_group = QGroupBox("Inference trace")
        trace_layout = QVBoxLayout(trace_group)
        self.trace_box = QTextEdit()
        self.trace_box.setReadOnly(True)
        trace_layout.addWidget(self.trace_box)
        layout.addWidget(trace_group, 1)

        result_group = QGroupBox("Working memory / college matches")
        result_layout = QVBoxLayout(result_group)
        self.result_box = QTextEdit()
        self.result_box.setReadOnly(True)
        result_layout.addWidget(self.result_box)
        layout.addWidget(result_group, 1)

        self.tabs.addTab(page, "Trace & Results")

    def _apply_styles(self) -> None:
        self.setStyleSheet(
            """
            QMainWindow, QWidget {
                background: #F7F9FC;
                color: #172B4D;
                font-family: "Segoe UI", Arial, sans-serif;
                font-size: 10pt;
            }
            QLabel#AppTitle {
                color: #12243A; font-size: 21pt;
                font-weight: 800; letter-spacing: 0.5px;
            }
            QLabel#AppSubtitle { color: #66788F; font-size: 9pt; }
            QLabel#ModeBadge {
                background: #E5EEF9; color: #245B99;
                border: 1px solid #C7D9EE; border-radius: 12px;
                padding: 8px 13px; font-size: 8.5pt; font-weight: 800;
            }
            QLabel#Intro {
                color: #52657C; background: #EDF3FA;
                border-left: 4px solid #4F83C2; border-radius: 7px;
                padding: 11px;
            }
            QLabel#SectionTitle { font-size: 13pt; font-weight: 750; color: #1B3554; }
            QLabel#Status {
                background: #EAF2FC; color: #275E9D;
                border: 1px solid #CDDCF0; border-radius: 11px;
                padding: 6px 10px; font-size: 8.5pt; font-weight: 700;
            }
            QLabel#SafetyNote {
                background: #FFF6E5; color: #76531D;
                border: 1px solid #F0D9A9; border-radius: 8px;
                padding: 8px; font-size: 8.5pt;
            }
            QLabel#Legend { color: #667A91; font-size: 8.5pt; padding: 5px; }
            QGroupBox {
                background: #FFFFFF; border: 1px solid #DCE4EE;
                border-radius: 10px; margin-top: 11px;
                padding: 13px 12px 11px 12px;
                font-weight: 750; color: #29415E;
            }
            QGroupBox::title {
                subcontrol-origin: margin; left: 11px; padding: 0 5px;
            }
            QTabWidget::pane {
                border: 1px solid #DCE4EE; border-radius: 8px;
                background: #FFFFFF; top: -1px;
            }
            QTabBar::tab {
                background: #EAF0F7; color: #405873;
                padding: 9px 15px; margin-right: 4px;
                border-top-left-radius: 7px; border-top-right-radius: 7px;
            }
            QTabBar::tab:selected {
                background: #FFFFFF; color: #1D568F; font-weight: 750;
                border: 1px solid #DCE4EE; border-bottom: 1px solid #FFFFFF;
            }
            QDoubleSpinBox, QSpinBox, QComboBox {
                background: #FFFFFF; border: 1px solid #CDD8E5;
                border-radius: 6px; padding: 7px 9px; min-height: 22px;
            }
            QCheckBox { spacing: 7px; color: #304760; padding: 4px 0; }
            QCheckBox::indicator { width: 17px; height: 17px; }
            QPushButton {
                border: 0; border-radius: 7px; padding: 9px 12px;
                font-weight: 700;
            }
            QPushButton#PrimaryButton { background: #245F9F; color: white; }
            QPushButton#PrimaryButton:hover { background: #1C4D83; }
            QPushButton#SecondaryButton {
                background: #DCEBFA; color: #1D568F;
                border: 1px solid #C2D9F1;
            }
            QPushButton#SecondaryButton:hover { background: #CDE0F5; }
            QPushButton#QuietButton {
                background: #F2F4F7; color: #53657A;
                border: 1px solid #E0E5EC;
            }
            QPushButton#PresetButton {
                background: #EDF3FA; color: #294D73;
                border: 1px solid #D6E2EF;
            }
            QPushButton#PresetButton:hover { background: #E0EBF7; }
            QTextEdit {
                background: #FFFFFF; border: 1px solid #E0E7EF;
                border-radius: 7px; padding: 8px; color: #30445C;
                selection-background-color: #CFE2F8;
            }
            QStatusBar { color: #6B7E93; background: #F7F9FC; }
            """
        )

    # ------------------------------------------------------------------
    # Student profile / presets
    # ------------------------------------------------------------------

    def _profile_values(self) -> dict[str, Any]:
        return {
            "pcm_percentage": self.pcm_spin.value(),
            "board_top20": self.top20_check.isChecked(),
            "jee_main_rank": self.main_rank_spin.value(),
            "jee_main_percentile": self.main_percentile_spin.value(),
            "jee_advanced_qualified": self.advanced_check.isChecked(),
            "jee_advanced_rank": self.advanced_rank_spin.value(),
            "kcet_rank": self.kcet_rank_spin.value(),
            "comedk_rank": self.comedk_rank_spin.value(),
        }

    def _initial_facts(self) -> set[str]:
        return build_initial_facts(**self._profile_values())

    def _load_preset(self, name: str, rebuild: bool = True) -> None:
        presets = {
            "Strong IIT profile": {
                "pcm_percentage": 96.0,
                "board_top20": False,
                "jee_main_rank": 450,
                "jee_main_percentile": 99.98,
                "jee_advanced_qualified": True,
                "jee_advanced_rank": 1200,
                "kcet_rank": 0,
                "comedk_rank": 0,
            },
            "NIT profile": {
                "pcm_percentage": 88.0,
                "board_top20": False,
                "jee_main_rank": 8500,
                "jee_main_percentile": 98.7,
                "jee_advanced_qualified": False,
                "jee_advanced_rank": 0,
                "kcet_rank": 0,
                "comedk_rank": 0,
            },
            "Bengaluru applicant": {
                "pcm_percentage": 91.0,
                "board_top20": False,
                "jee_main_rank": 55000,
                "jee_main_percentile": 96.8,
                "jee_advanced_qualified": False,
                "jee_advanced_rank": 0,
                "kcet_rank": 5200,
                "comedk_rank": 3100,
            },
            "No match example": {
                "pcm_percentage": 52.0,
                "board_top20": False,
                "jee_main_rank": 350000,
                "jee_main_percentile": 76.0,
                "jee_advanced_qualified": False,
                "jee_advanced_rank": 0,
                "kcet_rank": 55000,
                "comedk_rank": 32000,
            },
        }
        values = presets[name]
        widgets = {
            "pcm_percentage": self.pcm_spin,
            "jee_main_rank": self.main_rank_spin,
            "jee_main_percentile": self.main_percentile_spin,
            "jee_advanced_rank": self.advanced_rank_spin,
            "kcet_rank": self.kcet_rank_spin,
            "comedk_rank": self.comedk_rank_spin,
        }

        for widget in widgets.values():
            widget.blockSignals(True)
        self.top20_check.blockSignals(True)
        self.advanced_check.blockSignals(True)

        for key, widget in widgets.items():
            widget.setValue(values[key])
        self.top20_check.setChecked(values["board_top20"])
        self.advanced_check.setChecked(values["jee_advanced_qualified"])

        for widget in widgets.values():
            widget.blockSignals(False)
        self.top20_check.blockSignals(False)
        self.advanced_check.blockSignals(False)

        if rebuild:
            self._rebuild()

    def _inputs_changed(self, _value: Any = None) -> None:
        self._rebuild()

    def _mode_changed(self, _index: int) -> None:
        self._rebuild()

    def _target_changed(self, _index: int) -> None:
        if self.mode_combo.currentIndex() == 1:
            self._rebuild()

    # ------------------------------------------------------------------
    # Inference controller
    # ------------------------------------------------------------------

    def _rebuild(self) -> None:
        initial = self._initial_facts()

        if self.mode_combo.currentIndex() == 0:
            self.mode_badge.setText("FORWARD INFERENCE")
            self.diagram_title.setText("Forward-chaining derivation graph")
            (
                self.forward_steps,
                self.forward_known,
                self.forward_levels,
            ) = forward_chain(initial)
            self.forward_cursor = 0
            self._render_forward()
        else:
            self.mode_badge.setText("BACKWARD INFERENCE")
            self.diagram_title.setText("Backward-chaining AND–OR proof tree")
            self.backward_target = str(self.target_combo.currentData())
            self.backward_root, self.backward_events = backward_chain(
                self.backward_target,
                initial,
            )
            self.backward_cursor = 0
            self._render_backward()

    def _run_all(self) -> None:
        if self.mode_combo.currentIndex() == 0:
            self.forward_cursor = len(self.forward_steps)
            self._render_forward()
        else:
            self.backward_cursor = len(self.backward_events)
            self._render_backward()

    def _next_step(self) -> None:
        if self.mode_combo.currentIndex() == 0:
            self.forward_cursor = min(
                self.forward_cursor + 1, len(self.forward_steps)
            )
            self._render_forward()
        else:
            self.backward_cursor = min(
                self.backward_cursor + 1, len(self.backward_events)
            )
            self._render_backward()

    def _reset_steps(self) -> None:
        if self.mode_combo.currentIndex() == 0:
            self.forward_cursor = 0
            self._render_forward()
        else:
            self.backward_cursor = 0
            self._render_backward()

    # ------------------------------------------------------------------
    # Forward chaining
    # ------------------------------------------------------------------

    def _render_forward(self) -> None:
        initial = self._initial_facts()
        visible_steps = self.forward_steps[:self.forward_cursor]
        visible_facts = set(initial)
        levels = {fact: 0 for fact in initial}

        for step in visible_steps:
            visible_facts.add(step["fact"])
            levels[step["fact"]] = step["level"]

        self.scene.clear()
        if visible_facts:
            self._draw_forward_graph(visible_facts, levels, visible_steps)
        else:
            text = self.scene.addText("Enter student results to populate working memory.")
            text.setPos(60, 60)
            self.scene.setSceneRect(0, 0, 850, 220)
            self.diagram.reset_view()

        self.status_label.setText(
            f"{len(visible_steps)} / {len(self.forward_steps)} rule firings"
        )

        trace_lines = [
            "INITIAL WORKING MEMORY",
            "  " + (", ".join(pretty(f) for f in sorted(initial)) or "No facts entered."),
            "",
            "FORWARD-CHAINING AGENDA",
        ]
        if not visible_steps:
            trace_lines.append("  Ready. Press Next step or Run all.")
        for index, step in enumerate(visible_steps, start=1):
            rule = step["rule"]
            premises = " AND ".join(pretty(p) for p in rule.premises)
            trace_lines.append(
                f"  {index}. {rule.rule_id}: {premises} -> {pretty(rule.conclusion)}"
            )
        if visible_steps and len(visible_steps) == len(self.forward_steps):
            trace_lines.extend(["", "STOP: No additional rule can derive a new fact."])
        self.trace_box.setPlainText("\n".join(trace_lines))

        matches = [
            college for college in COLLEGES
            if college["key"] in visible_facts
        ]
        result_lines = [
            "STUDENT PROFILE",
            f"Class XII PCM aggregate: {self.pcm_spin.value():.2f}%",
            f"JEE Main AIR: {self.main_rank_spin.value() or 'Not entered'}",
            f"JEE Main percentile: {self.main_percentile_spin.value():.4f}",
            f"JEE Advanced qualified: {'Yes' if self.advanced_check.isChecked() else 'No'}",
            f"JEE Advanced rank: {self.advanced_rank_spin.value() or 'Not entered'}",
            f"KCET rank: {self.kcet_rank_spin.value() or 'Not entered'}",
            f"COMEDK rank: {self.comedk_rank_spin.value() or 'Not entered'}",
            "",
            f"Facts in working memory: {len(visible_facts)}",
            f"Newly inferred facts: {len(visible_facts - initial)}",
            "",
            "COLLEGE MATCHES",
        ]
        if not matches:
            result_lines.append("No matching college found")
        else:
            for group in ("IIT", "NIT", "Bengaluru"):
                group_matches = [
                    college for college in matches
                    if college["group"] == group
                ]
                if group_matches:
                    result_lines.append(f"\n{group}:")
                    for college in group_matches:
                        result_lines.append(f"  ✓ {college['name']}")
                        result_lines.append(f"      Route: {college['route']}")
                        result_lines.append(f"      Sample band: {college['threshold']}")

        result_lines.extend(["", "WORKING MEMORY"])
        for fact in sorted(visible_facts, key=lambda value: pretty(value).lower()):
            result_lines.append(f"  ✓ {pretty(fact)}")
        result_lines.extend(
            [
                "",
                "These are simulated rule matches only. They are not offers, "
                "official cutoffs, or admission guarantees.",
            ]
        )
        self.result_box.setPlainText("\n".join(result_lines))

    def _draw_forward_graph(
        self,
        facts: set[str],
        levels: dict[str, int],
        visible_steps: list[dict[str, Any]],
    ) -> None:
        grouped: dict[int, list[str]] = {}
        for fact in facts:
            grouped.setdefault(levels.get(fact, 0), []).append(fact)

        max_level = max(grouped) if grouped else 0
        max_nodes = max((len(items) for items in grouped.values()), default=1)
        width = max(1250.0, max_nodes * 250.0 + 120.0)
        y_positions = {
            level: 650.0 - level * 210.0
            for level in range(max_level + 1)
        }

        fact_positions: dict[str, QPointF] = {}
        fact_sizes: dict[str, tuple[float, float]] = {}
        for level, items in grouped.items():
            items.sort(key=lambda value: pretty(value).lower())
            gap = width / (len(items) + 1)
            for index, fact in enumerate(items, start=1):
                fact_positions[fact] = QPointF(gap * index, y_positions[level])
                fact_sizes[fact] = (220.0, 72.0)

        rule_positions: dict[str, QPointF] = {}
        rule_sizes: dict[str, tuple[float, float]] = {}
        for step in visible_steps:
            rule = step["rule"]
            if rule.conclusion not in fact_positions:
                continue
            conclusion_pos = fact_positions[rule.conclusion]
            premise_positions = [
                fact_positions[p] for p in rule.premises if p in fact_positions
            ]
            if not premise_positions:
                continue
            centre_x = sum(pos.x() for pos in premise_positions) / len(premise_positions)
            # Place each rule node between its premises and conclusion.
            rule_positions[rule.rule_id] = QPointF(
                (centre_x + conclusion_pos.x()) / 2,
                conclusion_pos.y() + 105.0,
            )
            rule_sizes[rule.rule_id] = (230.0, 88.0)

        for step in visible_steps:
            rule = step["rule"]
            rule_pos = rule_positions.get(rule.rule_id)
            if rule_pos is None:
                continue
            for premise in rule.premises:
                if premise in fact_positions:
                    draw_arrow(
                        self.scene,
                        fact_positions[premise],
                        rule_pos,
                        fact_sizes[premise],
                        rule_sizes[rule.rule_id],
                    )
            draw_arrow(
                self.scene,
                rule_pos,
                fact_positions[rule.conclusion],
                rule_sizes[rule.rule_id],
                fact_sizes[rule.conclusion],
            )

        for fact, pos in fact_positions.items():
            derived = levels.get(fact, 0) > 0
            draw_node(
                self.scene,
                {
                    "id": fact,
                    "kind": "fact",
                    "label": pretty(fact),
                    "status": True,
                },
                pos,
                force_kind="derived" if derived else "fact",
            )

        rules_by_id = {rule.rule_id: rule for rule in RULES}
        for rule_id, pos in rule_positions.items():
            rule = rules_by_id[rule_id]
            draw_node(
                self.scene,
                {
                    "id": rule_id,
                    "kind": "rule",
                    "label": f"{rule_id}  |  AND",
                    "detail": " AND ".join(pretty(p) for p in rule.premises),
                },
                pos,
                force_kind="rule",
            )

        for level in range(max_level + 1):
            label = "STUDENT INPUT FACTS" if level == 0 else f"DERIVATION LEVEL {level}"
            item = self.scene.addText(label, QFont("Segoe UI", 8, QFont.Weight.Bold))
            item.setDefaultTextColor(COLORS["muted"])
            item.setPos(16, y_positions[level] + 48)

        legend = self.scene.addText(
            "Green = fact     Amber = rule     Arrows = premises -> rule -> conclusion",
            QFont("Segoe UI", 8),
        )
        legend.setDefaultTextColor(COLORS["muted"])
        legend.setPos(16, 16)

        self.scene.setSceneRect(0, 0, width + 40, 730)
        self.diagram.reset_view()

    # ------------------------------------------------------------------
    # Backward chaining / AND–OR proof tree
    # ------------------------------------------------------------------

    def _tree_leaf_count(self, node: dict[str, Any]) -> int:
        if not node["children"]:
            return 1
        return sum(self._tree_leaf_count(child) for child in node["children"])

    def _tree_depth(self, node: dict[str, Any]) -> int:
        if not node["children"]:
            return 0
        return 1 + max(self._tree_depth(child) for child in node["children"])

    def _assign_tree_positions(
        self,
        node: dict[str, Any],
        depth: int,
        leaf_counter: list[int],
        positions: dict[str, QPointF],
    ) -> tuple[float, float]:
        if not node["children"]:
            x = 150.0 + leaf_counter[0] * 255.0
            leaf_counter[0] += 1
        else:
            child_x = []
            for child in node["children"]:
                low, high = self._assign_tree_positions(
                    child, depth + 1, leaf_counter, positions
                )
                child_x.append((low + high) / 2)
            x = (child_x[0] + child_x[-1]) / 2

        y = 90.0 + depth * 155.0
        positions[node["id"]] = QPointF(x, y)
        return x, x

    def _draw_tree_edges(
        self,
        node: dict[str, Any],
        positions: dict[str, QPointF],
    ) -> None:
        parent_pos = positions[node["id"]]
        for child in node["children"]:
            connector = "OR" if node["kind"] == "goal" else "AND"
            draw_arrow(
                self.scene,
                parent_pos,
                positions[child["id"]],
                diagram_node_size(node),
                diagram_node_size(child),
                connector,
            )
            self._draw_tree_edges(child, positions)

    def _draw_tree_nodes(
        self,
        node: dict[str, Any],
        positions: dict[str, QPointF],
        focus_id: str | None,
    ) -> None:
        draw_node(
            self.scene,
            node,
            positions[node["id"]],
            focus_id=focus_id,
        )
        for child in node["children"]:
            self._draw_tree_nodes(child, positions, focus_id)

    def _render_backward(self) -> None:
        if self.backward_root is None:
            return

        self.scene.clear()
        positions: dict[str, QPointF] = {}
        self._assign_tree_positions(
            self.backward_root,
            0,
            [0],
            positions,
        )

        focus_id = None
        if self.backward_cursor > 0:
            focus_id = self.backward_events[self.backward_cursor - 1]["node_id"]

        self._draw_tree_edges(self.backward_root, positions)
        self._draw_tree_nodes(self.backward_root, positions, focus_id)

        leaves = max(1, self._tree_leaf_count(self.backward_root))
        depth = self._tree_depth(self.backward_root)
        width = max(900.0, 320.0 + leaves * 255.0)
        height = 150.0 + depth * 155.0
        self.scene.setSceneRect(0, 0, width, height)
        self.diagram.reset_view()

        proved = bool(self.backward_root["status"])
        self.status_label.setText("Goal proved" if proved else "Goal not proved")

        trace = [
            "BACKWARD-CHAINING QUERY",
            f"  Prove: {pretty(self.backward_target)}",
            "",
            "DEPTH-FIRST PROOF TRACE",
        ]
        if self.backward_cursor == 0:
            trace.append("  Ready. Press Next step or Run all.")
        for index, event in enumerate(
            self.backward_events[:self.backward_cursor],
            start=1,
        ):
            trace.append(f"  {index}. {event['message']}")
        if self.backward_cursor == len(self.backward_events):
            trace.extend(["", "STOP: The target goal has been evaluated."])
        self.trace_box.setPlainText("\n".join(trace))

        result = [
            f"COLLEGE GOAL: {pretty(self.backward_target)}",
            f"Proof steps displayed: {self.backward_cursor} / {len(self.backward_events)}",
            "",
            "RESULT",
            (
                f"Rule conditions matched for: {pretty(self.backward_target)}"
                if proved else "No matching college found"
            ),
            "",
            "HOW TO READ THE TREE",
            "  OR: any alternative admission-route rule may prove the goal.",
            "  AND: every premise under a rule must be proved.",
            "  Green: proved. Red: unproved. Blue: current trace step.",
            "",
            "This is a simulated rule match, not a seat allotment or admission offer.",
        ]
        self.result_box.setPlainText("\n".join(result))


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("Student College Acceptance System")
    app.setOrganizationName("Educational AI Demonstrations")

    window = StudentCollegeApp()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
