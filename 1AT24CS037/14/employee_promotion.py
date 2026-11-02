"""
Employee Promotion System — Forward and Backward Chaining Demonstrator
========================================================================

A desktop GUI demonstrating rule-based promotion eligibility in a fictional
IT company. It uses a small, transparent, hierarchical promotion rule base.

This is an educational AI / knowledge-representation demonstration, not a
real employee appraisal or automated HR decision system.

Dependency handling:
    PySide6 is checked at startup and installed with the active Python
    interpreter when it is not available.

Run:
    python employee_promotion.py
"""

from __future__ import annotations

import importlib.util
import subprocess
import sys


def ensure_pyside6() -> None:
    """Install the GUI dependency into the Python interpreter running us."""
    if importlib.util.find_spec("PySide6") is not None:
        return

    print("PySide6 is not installed. Installing it for this Python interpreter...")
    try:
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "--upgrade", "PySide6"]
        )
    except subprocess.CalledProcessError as exc:
        raise SystemExit(
            "Could not install PySide6. Run this command manually:\n"
            f'  "{sys.executable}" -m pip install PySide6'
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
    QComboBox,
    QFrame,
    QGraphicsScene,
    QGraphicsView,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QSpinBox,
    QSplitter,
    QScrollArea,
    QStackedWidget,
    QTabWidget,
    QSizePolicy,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)


# ===========================================================================
# 1. KNOWLEDGE BASE
# ===========================================================================

INPUT_FACTS: dict[str, str] = {
    "excellent_rating": "Performance rating is 4.5/5 or higher",
    "technical_skills": "Strong technical skills",
    "architecture_design": "Architecture / system-design capability",
    "project_delivery": "Consistent successful project delivery",
    "cross_team_collaboration": "Effective cross-team collaboration",
    "technical_leadership": "Technical leadership demonstrated",
    "mentoring": "Mentors junior engineers",
    "people_management": "People-management experience",
    "stakeholder_communication": "Effective stakeholder communication",
}

DERIVED_LABELS: dict[str, str] = {
    "experience_3plus": "At least 3 years of IT experience",
    "experience_5plus": "At least 5 years of IT experience",
    "experience_7plus": "At least 7 years of IT experience",
    "high_performance": "High performance",
    "technical_capability": "Technical capability",
    "delivery_capability": "Delivery capability",
    "leadership_capability": "Leadership capability",
    "people_management_capability": "People-management capability",
    "senior_software_engineer": "Senior Software Engineer",
    "tech_lead": "Tech Lead",
    "engineering_manager": "Engineering Manager",
}

FACT_LABELS: dict[str, str] = {**INPUT_FACTS, **DERIVED_LABELS}

PROMOTION_GOALS: tuple[tuple[str, str], ...] = (
    ("senior_software_engineer", "Senior Software Engineer"),
    ("tech_lead", "Tech Lead"),
    ("engineering_manager", "Engineering Manager"),
)


@dataclass(frozen=True)
class Rule:
    rule_id: str
    premises: tuple[str, ...]
    conclusion: str
    explanation: str


# All rules are conjunctive: every premise listed in a rule is required.
# The promotion ladder is hierarchical:
# Employee -> Senior Software Engineer -> Tech Lead -> Engineering Manager.
RULES: tuple[Rule, ...] = (
    Rule(
        "R1",
        ("excellent_rating",),
        "high_performance",
        "A performance rating of at least 4.5/5 establishes high performance.",
    ),
    Rule(
        "R2",
        ("technical_skills", "architecture_design"),
        "technical_capability",
        "Strong technical skills AND architecture/system-design capability "
        "establish technical capability.",
    ),
    Rule(
        "R3",
        ("project_delivery", "cross_team_collaboration"),
        "delivery_capability",
        "Successful project delivery AND effective cross-team collaboration "
        "establish delivery capability.",
    ),
    Rule(
        "R4",
        ("technical_leadership", "mentoring"),
        "leadership_capability",
        "Demonstrated technical leadership AND mentoring establish leadership capability.",
    ),
    Rule(
        "R5",
        ("people_management", "stakeholder_communication"),
        "people_management_capability",
        "People-management experience AND effective stakeholder communication "
        "establish people-management capability.",
    ),
    Rule(
        "R6",
        (
            "experience_3plus",
            "high_performance",
            "technical_capability",
            "delivery_capability",
        ),
        "senior_software_engineer",
        "At least 3 years of experience AND high performance AND technical "
        "capability AND delivery capability qualify the employee for "
        "Senior Software Engineer.",
    ),
    Rule(
        "R7",
        (
            "senior_software_engineer",
            "experience_5plus",
            "leadership_capability",
        ),
        "tech_lead",
        "Senior Software Engineer readiness AND at least 5 years of experience "
        "AND leadership capability qualify the employee for Tech Lead.",
    ),
    Rule(
        "R8",
        (
            "tech_lead",
            "experience_7plus",
            "people_management_capability",
        ),
        "engineering_manager",
        "Tech Lead readiness AND at least 7 years of experience AND "
        "people-management capability qualify the employee for Engineering Manager.",
    ),
)

RULES_BY_CONCLUSION: dict[str, list[Rule]] = {}
for _rule in RULES:
    RULES_BY_CONCLUSION.setdefault(_rule.conclusion, []).append(_rule)


def pretty(fact: str) -> str:
    """Return a readable label for an internal fact name."""
    return FACT_LABELS.get(fact, fact.replace("_", " ").title())


def build_initial_facts(
    years_experience: int,
    checked_evidence: set[str],
) -> set[str]:
    """Convert the entered employee profile into initial working-memory facts."""
    facts = set(checked_evidence)

    if years_experience >= 3:
        facts.add("experience_3plus")
    if years_experience >= 5:
        facts.add("experience_5plus")
    if years_experience >= 7:
        facts.add("experience_7plus")

    return facts


def forward_chain(initial_facts: set[str]) -> tuple[list[dict[str, Any]], set[str], dict[str, int]]:
    """
    Repeatedly fire every rule whose premises are all known.

    Returns:
        steps: ordered list of rule firings
        known: final working memory
        levels: derivation level of each fact
    """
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
                level = max(levels.get(premise, 0) for premise in rule.premises) + 1
                known.add(rule.conclusion)
                levels[rule.conclusion] = level
                steps.append(
                    {
                        "rule": rule,
                        "fact": rule.conclusion,
                        "level": level,
                    }
                )
                changed = True

    return steps, known, levels


def backward_chain(
    target: str,
    initial_facts: set[str],
) -> tuple[dict[str, Any], list[dict[str, str]]]:
    """
    Construct an AND-OR proof tree for the requested promotion goal.

    A goal may be proved by any rule that concludes it (OR). All premises
    of a selected rule must be proved (AND).
    """
    events: list[dict[str, str]] = []
    counter = 0

    def next_id() -> str:
        nonlocal counter
        counter += 1
        return f"b{counter}"

    def prove(goal: str, stack: tuple[str, ...] = ()) -> dict[str, Any]:
        node: dict[str, Any] = {
            "id": next_id(),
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
            node["status"] = True
            node["kind"] = "fact"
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
                    "message": f"STOP: A cycle was detected while proving {pretty(goal)}.",
                }
            )
            return node

        candidate_rules = RULES_BY_CONCLUSION.get(goal, [])
        if not candidate_rules:
            events.append(
                {
                    "node_id": node["id"],
                    "message": f"FAIL: No fact or rule can prove {pretty(goal)}.",
                }
            )
            return node

        next_stack = stack + (goal,)

        for rule in candidate_rules:
            rule_node = {
                "id": next_id(),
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
                        f"{'has all premises proved' if rule_node['status'] else 'has at least one unproved premise'}."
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
# 2. DIAGRAM RENDERING
# ===========================================================================

PALETTE = {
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


def node_size(node: dict[str, Any]) -> tuple[float, float]:
    return (220.0, 82.0) if node.get("kind") == "rule" else (205.0, 70.0)


def add_arrow(
    scene: QGraphicsScene,
    start: QPointF,
    end: QPointF,
    start_size: tuple[float, float],
    end_size: tuple[float, float],
    label: str = "",
) -> None:
    """Draw a clipped connector and arrow head between two diagram nodes."""
    dx = end.x() - start.x()
    dy = end.y() - start.y()
    distance = max((dx * dx + dy * dy) ** 0.5, 1.0)
    ux, uy = dx / distance, dy / distance

    def edge_distance(half_w: float, half_h: float) -> float:
        candidates = []
        if abs(ux) > 1e-8:
            candidates.append(half_w / abs(ux))
        if abs(uy) > 1e-8:
            candidates.append(half_h / abs(uy))
        return min(candidates) if candidates else 0.0

    start_offset = edge_distance(start_size[0] / 2, start_size[1] / 2)
    end_offset = edge_distance(end_size[0] / 2, end_size[1] / 2) + 5.0
    p1 = QPointF(start.x() + ux * start_offset, start.y() + uy * start_offset)
    p2 = QPointF(end.x() - ux * end_offset, end.y() - uy * end_offset)

    scene.addLine(
        p1.x(), p1.y(), p2.x(), p2.y(),
        QPen(PALETTE["edge"], 2.0),
    )

    arrow_len = 10.0
    arrow_w = 5.0
    base = QPointF(p2.x() - ux * arrow_len, p2.y() - uy * arrow_len)
    perp = QPointF(-uy * arrow_w, ux * arrow_w)
    triangle = QPolygonF(
        [
            p2,
            QPointF(base.x() + perp.x(), base.y() + perp.y()),
            QPointF(base.x() - perp.x(), base.y() - perp.y()),
        ]
    )
    scene.addPolygon(
        triangle,
        QPen(PALETTE["edge"], 1.0),
        QBrush(PALETTE["edge"]),
    )

    if label:
        mid = QPointF((p1.x() + p2.x()) / 2, (p1.y() + p2.y()) / 2)
        item = scene.addText(label, QFont("Segoe UI", 8, QFont.Weight.Bold))
        item.setDefaultTextColor(PALETTE["muted"])
        item.setPos(mid.x() + 4, mid.y() - 15)


def add_node(
    scene: QGraphicsScene,
    node: dict[str, Any],
    centre: QPointF,
    focus_id: str | None = None,
    force_kind: str | None = None,
) -> None:
    """Draw one rounded node using QPainterPath (QGraphicsScene has no addRoundedRect)."""
    width, height = node_size(node)
    rect = QRectF(
        centre.x() - width / 2,
        centre.y() - height / 2,
        width,
        height,
    )

    if node.get("id") == focus_id:
        fill, border, border_width = (
            PALETTE["focus"], PALETTE["focus_border"], 3.2
        )
    elif force_kind == "rule" or node.get("kind") == "rule":
        fill, border, border_width = (
            PALETTE["rule"], PALETTE["rule_border"], 2.0
        )
    elif node.get("status") is True or force_kind == "derived":
        fill, border, border_width = (
            PALETTE["true"], PALETTE["true_border"], 2.2
        )
    elif node.get("status") is False:
        fill, border, border_width = (
            PALETTE["false"], PALETTE["false_border"], 1.8
        )
    else:
        fill, border, border_width = (
            PALETTE["fact"], PALETTE["fact_border"], 1.7
        )

    path = QPainterPath()
    path.addRoundedRect(rect, 12.0, 12.0)
    scene.addPath(path, QPen(border, border_width), QBrush(fill))

    label = node.get("label", "")
    detail = node.get("detail", "")
    if node.get("kind") == "goal":
        state = "PROVED" if node.get("status") else "NOT PROVED"
        display = f"{label}\n{state}"
    elif detail:
        display = f"{label}\n{detail}"
    else:
        display = label

    text_item = scene.addText(display, QFont("Segoe UI", 9, QFont.Weight.DemiBold))
    text_item.setDefaultTextColor(PALETTE["text"])
    text_item.setTextWidth(width - 18)
    bounds = text_item.boundingRect()
    text_item.setPos(
        rect.center().x() - bounds.width() / 2,
        rect.center().y() - bounds.height() / 2,
    )


class DiagramView(QGraphicsView):
    """Diagram canvas with wheel zoom and drag-to-pan."""

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        self.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)
        self.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
        self.setBackgroundBrush(QBrush(PALETTE["canvas"]))
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.zoom = 1.0

    def wheelEvent(self, event) -> None:  # noqa: N802 - Qt callback
        factor = 1.12 if event.angleDelta().y() > 0 else (1 / 1.12)
        updated = self.zoom * factor
        if 0.4 <= updated <= 3.0:
            self.zoom = updated
            self.scale(factor, factor)
        event.accept()

    def reset_view(self) -> None:
        self.resetTransform()
        self.zoom = 1.0
        if not self.scene().sceneRect().isNull():
            self.fitInView(
                self.scene().sceneRect(),
                Qt.AspectRatioMode.KeepAspectRatio,
            )


# ===========================================================================
# 3. MAIN GUI
# ===========================================================================

class EmployeePromotionApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Employee Promotion System | Forward & Backward Chaining")
        # Start within the current screen bounds instead of opening a window
        # wider than a small display. The minimum remains compact-display safe.
        screen = QApplication.primaryScreen()
        if screen is not None:
            available = screen.availableGeometry()
            initial_width = max(420, min(1380, available.width() - 24))
            initial_height = max(680, min(900, available.height() - 48))
        else:
            initial_width, initial_height = 1380, 900
        self.resize(initial_width, initial_height)
        # The UI switches to tabs automatically when two columns won't fit.
        self.setMinimumSize(420, 680)
        self._responsive_ready = False
        self._is_compact = False

        self.evidence_checks: dict[str, QCheckBox] = {}
        self.forward_steps: list[dict[str, Any]] = []
        self.forward_known: set[str] = set()
        self.forward_levels: dict[str, int] = {}
        self.forward_cursor = 0

        self.backward_root: dict[str, Any] | None = None
        self.backward_events: list[dict[str, str]] = []
        self.backward_cursor = 0
        self.backward_target = "senior_software_engineer"

        self._build_ui()
        self._apply_preset("Senior Engineer", rebuild=False)
        self._rebuild()

    # ------------------------------------------------------------------
    # UI setup
    # ------------------------------------------------------------------

    def _build_ui(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(12, 10, 12, 10)
        root.setSpacing(8)

        # Responsive header: title wraps on compact windows instead of being
        # clipped behind the right edge of the window.
        header = QHBoxLayout()
        header.setSpacing(8)
        title_box = QVBoxLayout()
        title_box.setSpacing(2)
        self.main_title = QLabel("EMPLOYEE PROMOTION SYSTEM")
        self.main_title.setObjectName("AppTitle")
        self.main_title.setWordWrap(True)
        self.main_subtitle = QLabel(
            "Rule-based HR knowledge model  •  Forward chaining  •  Backward chaining"
        )
        self.main_subtitle.setObjectName("AppSubtitle")
        self.main_subtitle.setWordWrap(True)
        title_box.addWidget(self.main_title)
        title_box.addWidget(self.main_subtitle)
        header.addLayout(title_box, 1)
        self.mode_badge = QLabel("FORWARD INFERENCE")
        self.mode_badge.setObjectName("ModeBadge")
        self.mode_badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header.addWidget(self.mode_badge, 0, Qt.AlignmentFlag.AlignVCenter)
        root.addLayout(header)

        # Build the employee-input panel.
        left = QWidget()
        left.setMinimumWidth(0)
        left.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(8, 8, 8, 8)
        left_layout.setSpacing(9)

        intro = QLabel(
            "Enter an employee profile. The rule engine evaluates the evidence "
            "against the promotion rules documented in README.md."
        )
        intro.setWordWrap(True)
        intro.setObjectName("Intro")
        left_layout.addWidget(intro)

        experience_group = QGroupBox("1  |  Employee experience")
        exp_layout = QHBoxLayout(experience_group)
        exp_layout.setContentsMargins(12, 16, 12, 12)
        exp_layout.setSpacing(10)
        exp_label = QLabel("Years of IT experience")
        exp_label.setWordWrap(True)
        exp_layout.addWidget(exp_label, 1)
        self.years_spin = QSpinBox()
        self.years_spin.setRange(0, 40)
        self.years_spin.setValue(4)
        self.years_spin.setSuffix(" years")
        self.years_spin.setMinimumWidth(112)
        self.years_spin.setMinimumHeight(38)
        self.years_spin.setSizePolicy(
            QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed
        )
        self.years_spin.valueChanged.connect(self._inputs_changed)
        exp_layout.addWidget(self.years_spin)
        left_layout.addWidget(experience_group)

        evidence_group = QGroupBox("2  |  Performance and competency evidence")
        evidence_layout = QVBoxLayout(evidence_group)
        evidence_layout.setContentsMargins(12, 16, 12, 12)
        evidence_layout.setSpacing(5)

        evidence_items = [
            ("excellent_rating", "Performance rating ≥ 4.5/5"),
            ("technical_skills", "Strong technical skills"),
            ("architecture_design", "Architecture / system design"),
            ("project_delivery", "Consistent project delivery"),
            ("cross_team_collaboration", "Cross-team collaboration"),
            ("technical_leadership", "Technical leadership"),
            ("mentoring", "Mentors junior engineers"),
            ("people_management", "People-management experience"),
            ("stakeholder_communication", "Stakeholder communication"),
        ]
        for key, label in evidence_items:
            check = QCheckBox(label)
            check.setObjectName("EvidenceCheck")
            check.setMinimumHeight(27)
            check.setSizePolicy(
                QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed
            )
            check.stateChanged.connect(self._inputs_changed)
            self.evidence_checks[key] = check
            evidence_layout.addWidget(check)
        left_layout.addWidget(evidence_group)

        preset_group = QGroupBox("Quick employee profiles")
        preset_layout = QGridLayout(preset_group)
        preset_layout.setContentsMargins(12, 16, 12, 12)
        preset_layout.setHorizontalSpacing(8)
        preset_layout.setVerticalSpacing(7)
        presets = [
            "Senior Engineer",
            "Tech Lead",
            "Engineering Manager",
            "No match example",
        ]
        for index, name in enumerate(presets):
            button = QPushButton(name)
            button.setObjectName("PresetButton")
            button.setMinimumHeight(38)
            button.setSizePolicy(
                QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed
            )
            button.clicked.connect(
                lambda checked=False, n=name: self._apply_preset(n)
            )
            preset_layout.addWidget(button, index // 2, index % 2)
        left_layout.addWidget(preset_group)

        mode_group = QGroupBox("3  |  Inference strategy")
        mode_layout = QVBoxLayout(mode_group)
        mode_layout.setContentsMargins(12, 16, 12, 12)
        mode_layout.setSpacing(6)
        mode_layout.addWidget(QLabel("Reasoning direction"))
        self.mode_combo = QComboBox()
        self.mode_combo.addItems(["Forward chaining", "Backward chaining"])
        self.mode_combo.setMinimumHeight(38)
        self.mode_combo.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed
        )
        self.mode_combo.currentIndexChanged.connect(self._mode_changed)
        mode_layout.addWidget(self.mode_combo)

        self.target_label = QLabel("Backward-chaining promotion goal")
        self.target_combo = QComboBox()
        for key, label in PROMOTION_GOALS:
            self.target_combo.addItem(label, key)
        self.target_combo.setMinimumHeight(38)
        self.target_combo.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed
        )
        self.target_combo.currentIndexChanged.connect(self._target_changed)
        self.target_label.hide()
        self.target_combo.hide()
        mode_layout.addWidget(self.target_label)
        mode_layout.addWidget(self.target_combo)
        left_layout.addWidget(mode_group)

        actions_group = QGroupBox("4  |  Execute inference")
        actions_layout = QGridLayout(actions_group)
        actions_layout.setContentsMargins(12, 16, 12, 12)
        actions_layout.setHorizontalSpacing(8)
        actions_layout.setVerticalSpacing(7)
        self.run_button = QPushButton("Run all")
        self.run_button.setObjectName("PrimaryButton")
        self.run_button.setMinimumHeight(40)
        self.run_button.clicked.connect(self._run_all)
        self.step_button = QPushButton("Next step  →")
        self.step_button.setObjectName("SecondaryButton")
        self.step_button.setMinimumHeight(40)
        self.step_button.clicked.connect(self._next_step)
        self.reset_button = QPushButton("Reset steps")
        self.reset_button.setObjectName("QuietButton")
        self.reset_button.setMinimumHeight(38)
        self.reset_button.clicked.connect(self._reset_steps)
        actions_layout.addWidget(self.run_button, 0, 0)
        actions_layout.addWidget(self.step_button, 0, 1)
        actions_layout.addWidget(self.reset_button, 1, 0, 1, 2)
        left_layout.addWidget(actions_group)

        notice = QLabel(
            "Educational simulation only. These illustrative rules are not a "
            "validated HR policy and must not be used to make real employment decisions."
        )
        notice.setWordWrap(True)
        notice.setObjectName("Notice")
        left_layout.addWidget(notice)
        left_layout.addStretch(1)

        # The input panel is independently scrollable. This prevents the
        # evidence list from being compressed when the window is short.
        self.left_scroll = QScrollArea()
        self.left_scroll.setWidgetResizable(True)
        self.left_scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.left_scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        self.left_scroll.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )
        self.left_scroll.setWidget(left)

        # Build the diagram / trace / result panel.
        self.right_panel = QWidget()
        self.right_panel.setMinimumWidth(0)
        self.right_panel.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
        )
        right_layout = QVBoxLayout(self.right_panel)
        right_layout.setContentsMargins(8, 8, 8, 8)
        right_layout.setSpacing(9)

        diagram_header = QHBoxLayout()
        self.diagram_title = QLabel("Forward-chaining derivation graph")
        self.diagram_title.setObjectName("SectionTitle")
        self.diagram_title.setWordWrap(True)
        self.status_label = QLabel("Ready")
        self.status_label.setObjectName("Status")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        diagram_header.addWidget(self.diagram_title, 1)
        diagram_header.addWidget(self.status_label, 0, Qt.AlignmentFlag.AlignTop)
        right_layout.addLayout(diagram_header)

        self.scene = QGraphicsScene(self)
        self.diagram = DiagramView()
        self.diagram.setScene(self.scene)
        self.diagram.setMinimumHeight(340)
        self.diagram.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
        )
        right_layout.addWidget(self.diagram, 3)

        self.lower_splitter = QSplitter(Qt.Orientation.Horizontal)
        self.lower_splitter.setChildrenCollapsible(False)

        trace_group = QGroupBox("Inference trace")
        trace_layout = QVBoxLayout(trace_group)
        self.trace_box = QTextEdit()
        self.trace_box.setReadOnly(True)
        self.trace_box.setMinimumHeight(130)
        trace_layout.addWidget(self.trace_box)
        self.lower_splitter.addWidget(trace_group)

        result_group = QGroupBox("Working memory / promotion result")
        result_layout = QVBoxLayout(result_group)
        self.result_box = QTextEdit()
        self.result_box.setReadOnly(True)
        self.result_box.setMinimumHeight(130)
        result_layout.addWidget(self.result_box)
        self.lower_splitter.addWidget(result_group)
        self.lower_splitter.setSizes([520, 430])
        right_layout.addWidget(self.lower_splitter, 2)

        # Wide layout: side-by-side. Compact layout: tabs, so neither column
        # is squeezed into an unreadable sliver on portrait/narrow displays.
        self.content_stack = QStackedWidget()

        self.wide_page = QWidget()
        wide_layout = QHBoxLayout(self.wide_page)
        wide_layout.setContentsMargins(0, 0, 0, 0)
        self.wide_splitter = QSplitter(Qt.Orientation.Horizontal)
        self.wide_splitter.setChildrenCollapsible(False)
        self.wide_splitter.addWidget(self.left_scroll)
        self.wide_splitter.addWidget(self.right_panel)
        self.wide_splitter.setStretchFactor(0, 0)
        self.wide_splitter.setStretchFactor(1, 1)
        self.wide_splitter.setSizes([410, 940])
        wide_layout.addWidget(self.wide_splitter)

        self.compact_page = QWidget()
        compact_layout = QVBoxLayout(self.compact_page)
        compact_layout.setContentsMargins(0, 0, 0, 0)
        self.compact_tabs = QTabWidget()
        self.compact_tabs.setDocumentMode(True)
        compact_layout.addWidget(self.compact_tabs)

        self.content_stack.addWidget(self.wide_page)
        self.content_stack.addWidget(self.compact_page)
        root.addWidget(self.content_stack, 1)

        self.statusBar().showMessage(
            "Tip: use the mouse wheel to zoom the diagram and drag to pan."
        )
        self._apply_styles()
        self._responsive_ready = True
        self._update_responsive_layout()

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
                color: #12243A;
                font-size: 21pt;
                font-weight: 800;
                letter-spacing: 0.4px;
            }
            QLabel#AppSubtitle { color: #66788F; font-size: 9pt; }
            QLabel#ModeBadge {
                background: #E5EEF9; color: #245B99;
                border: 1px solid #C7D9EE; border-radius: 12px;
                padding: 7px 10px; font-size: 8pt; font-weight: 800;
            }
            QLabel#Intro {
                color: #52657C; background: #EDF3FA;
                border-left: 4px solid #4F83C2; border-radius: 7px;
                padding: 10px;
            }
            QLabel#SectionTitle {
                font-size: 12pt; font-weight: 750; color: #1B3554;
            }
            QLabel#Status {
                background: #EAF2FC; color: #275E9D;
                border: 1px solid #CDDCF0; border-radius: 10px;
                padding: 6px 9px; font-size: 8pt; font-weight: 700;
            }
            QGroupBox {
                background: #FFFFFF; border: 1px solid #DCE4EE;
                border-radius: 10px; margin-top: 11px;
                padding: 10px 8px 8px 8px;
                font-weight: 750; color: #29415E;
            }
            QGroupBox::title {
                subcontrol-origin: margin; left: 11px; padding: 0 5px;
            }
            QCheckBox { spacing: 8px; color: #304760; padding: 3px 0; }
            QCheckBox::indicator { width: 17px; height: 17px; }
            QSpinBox, QComboBox {
                background: #FFFFFF; border: 1px solid #CDD8E5;
                border-radius: 6px; padding: 6px 8px; min-height: 24px;
            }
            QComboBox { combobox-popup: 0; }
            QPushButton {
                border: 0; border-radius: 7px; padding: 8px 9px;
                font-weight: 700;
            }
            QPushButton#PrimaryButton { background: #245F9F; color: white; }
            QPushButton#PrimaryButton:hover { background: #1C4D83; }
            QPushButton#SecondaryButton {
                background: #DCEBFA; color: #1D568F;
                border: 1px solid #C2D9F1;
            }
            QPushButton#SecondaryButton:hover { background: #CDE0F5; }
            QPushButton#PresetButton {
                background: #EDF3FA; color: #294D73;
                border: 1px solid #D6E2EF;
            }
            QPushButton#PresetButton:hover { background: #E0EBF7; }
            QPushButton#QuietButton {
                background: #F2F4F7; color: #53657A;
                border: 1px solid #E0E5EC;
            }
            QLabel#Notice {
                background: #FFF6E5; color: #76531D;
                border: 1px solid #F0D9A9; border-radius: 8px;
                padding: 9px; font-size: 8.5pt;
            }
            QTextEdit {
                background: #FFFFFF; border: 1px solid #E0E7EF;
                border-radius: 7px; padding: 7px; color: #30445C;
                selection-background-color: #CFE2F8;
            }
            QTabWidget::pane {
                border: 1px solid #DCE4EE; border-radius: 7px;
                background: #F7F9FC; top: -1px;
            }
            QTabBar::tab {
                background: #EAF0F7; color: #39536F;
                border: 1px solid #DCE4EE; padding: 8px 14px;
                min-height: 24px; font-weight: 700;
            }
            QTabBar::tab:selected {
                background: #FFFFFF; color: #1D568F;
                border-bottom-color: #FFFFFF;
            }
            QStatusBar { color: #6B7E93; background: #F7F9FC; }
            """
        )

    def _update_responsive_layout(self) -> None:
        """Use a split view on wide screens and dedicated tabs on narrow ones."""
        if not getattr(self, "_responsive_ready", False):
            return

        compact = self.width() < 980
        if compact == self._is_compact:
            return
        self._is_compact = compact

        if compact:
            # Move the two existing panels out of the wide splitter and into
            # separate tabs. A narrow window therefore never crushes both
            # panels into columns that are too small to read.
            if self.wide_splitter.indexOf(self.left_scroll) >= 0:
                self.left_scroll.setParent(None)
            if self.wide_splitter.indexOf(self.right_panel) >= 0:
                self.right_panel.setParent(None)
            if self.compact_tabs.indexOf(self.left_scroll) < 0:
                self.compact_tabs.addTab(self.left_scroll, "Employee profile")
            if self.compact_tabs.indexOf(self.right_panel) < 0:
                self.compact_tabs.addTab(self.right_panel, "Inference results")

            self.content_stack.setCurrentWidget(self.compact_page)
            self.mode_badge.hide()
            self.main_title.setStyleSheet("font-size: 15pt;")
            self.main_subtitle.setStyleSheet("font-size: 8pt;")
            self.lower_splitter.setOrientation(Qt.Orientation.Vertical)
            self.lower_splitter.setSizes([230, 230])
            self.diagram.setMinimumHeight(320)
            self.compact_tabs.setCurrentIndex(0)
        else:
            # Restore the original side-by-side desktop presentation.
            for widget in (self.left_scroll, self.right_panel):
                index = self.compact_tabs.indexOf(widget)
                if index >= 0:
                    self.compact_tabs.removeTab(index)
                    widget.setParent(None)
                if self.wide_splitter.indexOf(widget) < 0:
                    self.wide_splitter.addWidget(widget)

            self.content_stack.setCurrentWidget(self.wide_page)
            self.mode_badge.show()
            self.main_title.setStyleSheet("font-size: 21pt;")
            self.main_subtitle.setStyleSheet("font-size: 9pt;")
            self.lower_splitter.setOrientation(Qt.Orientation.Horizontal)
            self.lower_splitter.setSizes([520, 430])
            self.diagram.setMinimumHeight(400)
            self.wide_splitter.setSizes([410, max(700, self.width() - 450)])

    def resizeEvent(self, event) -> None:  # noqa: N802 - Qt callback
        super().resizeEvent(event)
        self._update_responsive_layout()

    # ------------------------------------------------------------------
    # Profile input and preset handling
    # ------------------------------------------------------------------

    def _selected_evidence(self) -> set[str]:
        return {
            key for key, check in self.evidence_checks.items()
            if check.isChecked()
        }

    def _initial_facts(self) -> set[str]:
        return build_initial_facts(
            self.years_spin.value(),
            self._selected_evidence(),
        )

    def _apply_preset(self, name: str, rebuild: bool = True) -> None:
        presets = {
            "Senior Engineer": (
                4,
                {
                    "excellent_rating", "technical_skills", "architecture_design",
                    "project_delivery", "cross_team_collaboration",
                },
            ),
            "Tech Lead": (
                6,
                {
                    "excellent_rating", "technical_skills", "architecture_design",
                    "project_delivery", "cross_team_collaboration",
                    "technical_leadership", "mentoring",
                },
            ),
            "Engineering Manager": (
                8,
                {
                    "excellent_rating", "technical_skills", "architecture_design",
                    "project_delivery", "cross_team_collaboration",
                    "technical_leadership", "mentoring", "people_management",
                    "stakeholder_communication",
                },
            ),
            "No match example": (2, {"technical_skills"}),
        }
        years, facts = presets[name]

        self.years_spin.blockSignals(True)
        self.years_spin.setValue(years)
        self.years_spin.blockSignals(False)

        for key, check in self.evidence_checks.items():
            check.blockSignals(True)
            check.setChecked(key in facts)
            check.blockSignals(False)

        if rebuild:
            self._rebuild()

    def _inputs_changed(self, _value: int = 0) -> None:
        self._rebuild()

    def _mode_changed(self, _index: int) -> None:
        backward = self.mode_combo.currentIndex() == 1
        self.target_label.setVisible(backward)
        self.target_combo.setVisible(backward)
        self._rebuild()

    def _target_changed(self, _index: int) -> None:
        if self.mode_combo.currentIndex() == 1:
            self._rebuild()

    # ------------------------------------------------------------------
    # Execution controls
    # ------------------------------------------------------------------

    def _rebuild(self) -> None:
        initial = self._initial_facts()

        if self.mode_combo.currentIndex() == 0:
            self.mode_badge.setText("FORWARD INFERENCE")
            self.diagram_title.setText("Forward-chaining derivation graph")
            self.forward_steps, self.forward_known, self.forward_levels = (
                forward_chain(initial)
            )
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
    # Forward-chaining rendering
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
            item = self.scene.addText(
                "Enter an employee profile to populate the working memory.",
                QFont("Segoe UI", 13),
            )
            item.setPos(60, 70)
            self.scene.setSceneRect(0, 0, 800, 220)
            self.diagram.reset_view()

        self.status_label.setText(
            f"{len(visible_steps)} / {len(self.forward_steps)} rule firings"
        )

        trace = [
            "INITIAL WORKING MEMORY",
            "  " + (", ".join(pretty(f) for f in sorted(initial)) or "No facts entered."),
            "",
            "FORWARD-CHAINING AGENDA",
        ]
        if not visible_steps:
            trace.append("  Ready. Press Next step or Run all.")
        for index, step in enumerate(visible_steps, start=1):
            rule = step["rule"]
            left = " AND ".join(pretty(p) for p in rule.premises)
            trace.append(
                f"  {index}. {rule.rule_id}: {left} -> {pretty(rule.conclusion)}"
            )
            trace.append(f"     INFER: {pretty(step['fact'])}")
        if visible_steps and len(visible_steps) == len(self.forward_steps):
            trace.extend(["", "STOP: No additional rule can derive a new fact."])
        self.trace_box.setPlainText("\n".join(trace))

        derived = visible_facts - initial
        matched = [
            key for key, _label in PROMOTION_GOALS if key in visible_facts
        ]
        highest = matched[-1] if matched else None

        result = [
            f"Years of IT experience: {self.years_spin.value()}",
            f"Facts in working memory: {len(visible_facts)}",
            f"Newly inferred facts: {len(derived)}",
            "",
            "PROMOTION RESULT",
        ]
        if highest:
            result.append(f"Highest promotion level matched: {pretty(highest)}")
            result.append("")
            result.append("Promotion ladder reached:")
            for goal in matched:
                result.append(f"  ✓ {pretty(goal)}")
        else:
            result.append("No matching promotion found")

        result.extend(["", "WORKING MEMORY"])
        for fact in sorted(
            visible_facts,
            key=lambda f: (levels.get(f, 0), pretty(f).lower()),
        ):
            result.append(f"  ✓ {pretty(fact)}")

        result.extend(
            [
                "",
                "Note: promotion levels are derived only from the illustrative "
                "rules in this application. They are not an HR recommendation.",
            ]
        )
        self.result_box.setPlainText("\n".join(result))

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
        max_count = max((len(items) for items in grouped.values()), default=1)
        width = max(1150.0, max_count * 255.0 + 100.0)
        positions: dict[str, QPointF] = {}
        sizes: dict[str, tuple[float, float]] = {}

        # Initial facts are at the bottom; inferred facts move upward.
        y_for_level = {
            level: 600.0 - level * 205.0
            for level in range(max_level + 1)
        }

        for level, items in grouped.items():
            items.sort(key=lambda key: pretty(key).lower())
            gap = width / (len(items) + 1)
            for index, fact in enumerate(items, start=1):
                positions[fact] = QPointF(gap * index, y_for_level[level])
                sizes[fact] = (205.0, 70.0)

        rule_positions: dict[str, QPointF] = {}
        rule_sizes: dict[str, tuple[float, float]] = {}
        for step in visible_steps:
            rule = step["rule"]
            conclusion = rule.conclusion
            if conclusion not in positions:
                continue
            conclusion_pos = positions[conclusion]
            rule_positions[rule.rule_id] = QPointF(
                conclusion_pos.x(),
                conclusion_pos.y() + 108.0,
            )
            rule_sizes[rule.rule_id] = (220.0, 82.0)

        # Connect premise facts -> rule node -> conclusion fact.
        for step in visible_steps:
            rule = step["rule"]
            rule_pos = rule_positions.get(rule.rule_id)
            if rule_pos is None:
                continue
            for premise in rule.premises:
                if premise in positions:
                    add_arrow(
                        self.scene,
                        positions[premise],
                        rule_pos,
                        sizes[premise],
                        rule_sizes[rule.rule_id],
                    )
            add_arrow(
                self.scene,
                rule_pos,
                positions[rule.conclusion],
                rule_sizes[rule.rule_id],
                sizes[rule.conclusion],
            )

        for fact, pos in positions.items():
            is_derived = levels.get(fact, 0) > 0
            add_node(
                self.scene,
                {
                    "id": fact,
                    "kind": "fact",
                    "label": pretty(fact),
                    "status": True,
                },
                pos,
                force_kind="derived" if is_derived else "fact",
            )

        rules_by_id = {rule.rule_id: rule for rule in RULES}
        for rule_id, pos in rule_positions.items():
            rule = rules_by_id[rule_id]
            add_node(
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
            label = "EMPLOYEE INPUT FACTS" if level == 0 else f"INFERENCE LEVEL {level}"
            item = self.scene.addText(
                label,
                QFont("Segoe UI", 8, QFont.Weight.Bold),
            )
            item.setDefaultTextColor(PALETTE["muted"])
            item.setPos(18, y_for_level[level] + 48)

        legend = self.scene.addText(
            "Green = known / inferred fact     Amber = rule     "
            "Arrows = premises -> rule -> conclusion",
            QFont("Segoe UI", 8),
        )
        legend.setDefaultTextColor(PALETTE["muted"])
        legend.setPos(18, 18)

        self.scene.setSceneRect(0, 0, width + 35, 690)
        self.diagram.reset_view()

    # ------------------------------------------------------------------
    # Backward-chaining rendering
    # ------------------------------------------------------------------

    def _leaf_count(self, node: dict[str, Any]) -> int:
        if not node["children"]:
            return 1
        return sum(self._leaf_count(child) for child in node["children"])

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
            x = 145.0 + leaf_counter[0] * 250.0
            leaf_counter[0] += 1
        else:
            child_centres = []
            for child in node["children"]:
                low, high = self._assign_tree_positions(
                    child, depth + 1, leaf_counter, positions
                )
                child_centres.append((low + high) / 2)
            x = (child_centres[0] + child_centres[-1]) / 2

        y = 90.0 + depth * 155.0
        positions[node["id"]] = QPointF(x, y)
        return x, x

    def _draw_tree_edges(
        self,
        node: dict[str, Any],
        positions: dict[str, QPointF],
    ) -> None:
        parent = positions[node["id"]]
        for child in node["children"]:
            connector = "OR" if node["kind"] == "goal" else "AND"
            add_arrow(
                self.scene,
                parent,
                positions[child["id"]],
                node_size(node),
                node_size(child),
                connector,
            )
            self._draw_tree_edges(child, positions)

    def _draw_tree_nodes(
        self,
        node: dict[str, Any],
        positions: dict[str, QPointF],
        focus_id: str | None,
    ) -> None:
        add_node(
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

        leaves = max(1, self._leaf_count(self.backward_root))
        depth = self._tree_depth(self.backward_root)
        width = max(900.0, 290.0 + leaves * 250.0)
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
            trace.extend(["", "STOP: The goal has been fully evaluated."])
        self.trace_box.setPlainText("\n".join(trace))

        result = [
            f"Promotion goal: {pretty(self.backward_target)}",
            f"Proof steps displayed: {self.backward_cursor} / {len(self.backward_events)}",
            "",
            "PROMOTION RESULT",
            (
                f"Promotion criteria satisfied: {pretty(self.backward_target)}"
                if proved else "No matching promotion found"
            ),
            "",
            "HOW TO READ THE PROOF TREE",
            "  OR: any alternative rule branch can prove a goal.",
            "  AND: every premise below a rule must be proved.",
            "  Green: proved. Red: not proved. Blue: current trace step.",
            "",
            "This is a proof against the sample rule base, not an HR decision.",
        ]
        self.result_box.setPlainText("\n".join(result))


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("Employee Promotion System")
    app.setOrganizationName("Educational AI Demonstrations")

    window = EmployeePromotionApp()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
