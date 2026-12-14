"""
Chaining Lab — Forward and Backward Chaining Demonstrator
==========================================================

An educational, rule-based demonstration of forward chaining and backward
chaining using a toy disease-symptom knowledge base.

This is NOT a medical diagnostic tool. The rules are simplified examples
created only to demonstrate symbolic inference.

Requirements:
    Python 3.10+
    PySide6

Install:
    python -m pip install PySide6

Run:
    python chaining_lab.py
"""

from __future__ import annotations

import sys
import subprocess
from dataclasses import dataclass
from typing import Any


def ensure_dependencies() -> None:
    """Install PySide6 automatically when it is not available."""
    try:
        import PySide6  # noqa: F401
    except ImportError:
        print("PySide6 is not installed. Installing it now...")
        try:
            subprocess.check_call(
                [sys.executable, "-m", "pip", "install", "PySide6"]
            )
        except subprocess.CalledProcessError as exc:
            raise SystemExit(
                "Could not install PySide6. Run this command manually:\n"
                f'  "{sys.executable}" -m pip install PySide6'
            ) from exc


ensure_dependencies()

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
    QSplitter,
    QTextEdit,
    QVBoxLayout,
    QWidget,
    QCheckBox,
)


# ---------------------------------------------------------------------------
# Knowledge base
# ---------------------------------------------------------------------------

SYMPTOMS: dict[str, str] = {
    "fever": "Fever",
    "cough": "Cough",
    "body_aches": "Body aches",
    "chills": "Chills",
    "sneezing": "Sneezing",
    "runny_nose": "Runny nose",
    "sore_throat": "Sore throat",
    "itchy_eyes": "Itchy eyes",
    "swollen_nodes": "Swollen lymph nodes",
}

DISEASES: dict[str, str] = {
    "flu": "Flu-like illness",
    "common_cold": "Common cold",
    "allergy": "Allergic rhinitis",
    "strep_throat": "Strep-throat pattern",
}

FACT_LABELS: dict[str, str] = {
    **SYMPTOMS,
    **DISEASES,
    "respiratory_pattern": "Respiratory pattern",
    "viral_pattern": "Viral pattern",
    "nasal_pattern": "Nasal pattern",
}


@dataclass(frozen=True)
class Rule:
    rule_id: str
    premises: tuple[str, ...]
    conclusion: str
    explanation: str


RULES: tuple[Rule, ...] = (
    Rule(
        "R1",
        ("fever", "cough"),
        "respiratory_pattern",
        "Fever AND cough imply a respiratory pattern.",
    ),
    Rule(
        "R2",
        ("body_aches", "respiratory_pattern"),
        "flu",
        "Body aches AND a respiratory pattern support a flu-like pattern.",
    ),
    Rule(
        "R3",
        ("fever", "chills"),
        "viral_pattern",
        "Fever AND chills imply a viral pattern.",
    ),
    Rule(
        "R4",
        ("body_aches", "viral_pattern"),
        "flu",
        "Body aches AND a viral pattern support a flu-like pattern.",
    ),
    Rule(
        "R5",
        ("sneezing", "runny_nose"),
        "nasal_pattern",
        "Sneezing AND a runny nose imply a nasal pattern.",
    ),
    Rule(
        "R6",
        ("sore_throat", "nasal_pattern"),
        "common_cold",
        "Sore throat AND a nasal pattern support a common-cold pattern.",
    ),
    Rule(
        "R7",
        ("itchy_eyes", "nasal_pattern"),
        "allergy",
        "Itchy eyes AND a nasal pattern support an allergy pattern.",
    ),
    Rule(
        "R8",
        ("fever", "sore_throat", "swollen_nodes"),
        "strep_throat",
        "Fever AND sore throat AND swollen lymph nodes support a strep-throat pattern.",
    ),
)

RULES_BY_CONCLUSION: dict[str, list[Rule]] = {}
for _rule in RULES:
    RULES_BY_CONCLUSION.setdefault(_rule.conclusion, []).append(_rule)


def pretty(fact: str) -> str:
    """Convert an internal predicate name into a readable label."""
    return FACT_LABELS.get(
        fact,
        fact.replace("_", " ").strip().title(),
    )


def disease_match_result(known_facts: set[str]) -> list[str] | str:
    """Return matched disease-pattern labels, or the required no-match text."""
    matches = [DISEASES[key] for key in DISEASES if key in known_facts]
    if not matches:
        return "No matching disease foudn"
    return matches


def make_forward_plan(initial_facts: set[str]) -> tuple[list[dict[str, Any]], dict[str, int]]:
    """
    Run a simple forward-chaining agenda until no new facts can be inferred.

    Returns:
        steps: one item for each rule firing
        levels: derivation depth for every known fact
    """
    known = set(initial_facts)
    levels = {fact: 0 for fact in initial_facts}
    steps: list[dict[str, Any]] = []

    changed = True
    while changed:
        changed = False

        for rule in RULES:
            if all(premise in known for premise in rule.premises):
                if rule.conclusion in known:
                    continue

                depth = max(levels.get(p, 0) for p in rule.premises) + 1
                known.add(rule.conclusion)
                levels[rule.conclusion] = depth
                steps.append(
                    {
                        "rule": rule,
                        "fact": rule.conclusion,
                        "level": depth,
                        "known_after": set(known),
                    }
                )
                changed = True

    return steps, levels


def make_backward_proof(
    target: str,
    initial_facts: set[str],
) -> tuple[dict[str, Any], list[dict[str, str]]]:
    """
    Build an AND-OR proof tree for a target fact.

    A goal can be proved by any applicable rule (OR). Every premise of a
    selected rule must be proved (AND). Known symptoms are successful leaves.
    """
    events: list[dict[str, str]] = []
    counter = 0

    def new_id() -> str:
        nonlocal counter
        counter += 1
        return f"n{counter}"

    def prove(goal: str, stack: tuple[str, ...] = ()) -> dict[str, Any]:
        node_id = new_id()
        node: dict[str, Any] = {
            "id": node_id,
            "kind": "goal",
            "key": goal,
            "label": pretty(goal),
            "status": False,
            "children": [],
        }

        events.append(
            {
                "node_id": node_id,
                "message": f"GOAL: Can {pretty(goal)} be proved?",
            }
        )

        if goal in initial_facts:
            node["status"] = True
            events.append(
                {
                    "node_id": node_id,
                    "message": f"FACT FOUND: {pretty(goal)} is in working memory.",
                }
            )
            return node

        if goal in stack:
            node["label"] += "\n(cycle stopped)"
            events.append(
                {
                    "node_id": node_id,
                    "message": f"STOP: A cycle was detected while proving {pretty(goal)}.",
                }
            )
            return node

        supporting_rules = RULES_BY_CONCLUSION.get(goal, [])
        if not supporting_rules:
            events.append(
                {
                    "node_id": node_id,
                    "message": f"FAIL: No fact or rule can prove {pretty(goal)}.",
                }
            )
            return node

        next_stack = stack + (goal,)
        for rule in supporting_rules:
            rule_node_id = new_id()
            rule_node: dict[str, Any] = {
                "id": rule_node_id,
                "kind": "rule",
                "key": rule.rule_id,
                "label": f"{rule.rule_id}  |  AND",
                "detail": " ∧ ".join(pretty(p) for p in rule.premises),
                "status": False,
                "children": [],
            }
            node["children"].append(rule_node)

            events.append(
                {
                    "node_id": rule_node_id,
                    "message": (
                        f"TRY {rule.rule_id}: "
                        f"{' AND '.join(pretty(p) for p in rule.premises)} "
                        f"→ {pretty(rule.conclusion)}"
                    ),
                }
            )

            for premise in rule.premises:
                child = prove(premise, next_stack)
                rule_node["children"].append(child)

            rule_node["status"] = all(
                child["status"] for child in rule_node["children"]
            )
            outcome = "SUCCESS" if rule_node["status"] else "FAILURE"
            events.append(
                {
                    "node_id": rule_node_id,
                    "message": (
                        f"{outcome}: Rule {rule.rule_id} "
                        f"{'has all premises proved' if rule_node['status'] else 'has at least one unproved premise'}."
                    ),
                }
            )

        node["status"] = any(child["status"] for child in node["children"])
        outcome = "PROVED" if node["status"] else "NOT PROVED"
        events.append(
            {
                "node_id": node_id,
                "message": f"RESULT: {pretty(goal)} is {outcome}.",
            }
        )
        return node

    root = prove(target)
    return root, events


# ---------------------------------------------------------------------------
# Diagram rendering
# ---------------------------------------------------------------------------

COLORS = {
    "canvas": QColor("#F4F7FB"),
    "text": QColor("#172B4D"),
    "muted": QColor("#62748A"),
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


class DiagramView(QGraphicsView):
    """A pannable and zoomable proof-diagram canvas."""

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        self.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)
        self.setViewportUpdateMode(QGraphicsView.ViewportUpdateMode.FullViewportUpdate)
        self.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
        self.setBackgroundBrush(QBrush(COLORS["canvas"]))
        self.setFrameShape(QFrame.Shape.NoFrame)
        self._zoom = 1.0

    def wheelEvent(self, event) -> None:  # noqa: N802 - Qt method name
        if event.angleDelta().y() > 0:
            factor = 1.12
        else:
            factor = 1 / 1.12
        new_zoom = self._zoom * factor
        if 0.45 <= new_zoom <= 2.7:
            self._zoom = new_zoom
            self.scale(factor, factor)
        event.accept()

    def reset_zoom(self) -> None:
        self.resetTransform()
        self._zoom = 1.0


def _node_geometry(node: dict[str, Any]) -> tuple[float, float]:
    if node.get("kind") == "rule":
        return 202.0, 80.0
    return 174.0, 66.0


def _draw_arrow(
    scene: QGraphicsScene,
    start: QPointF,
    end: QPointF,
    start_size: tuple[float, float],
    end_size: tuple[float, float],
    label: str = "",
) -> None:
    """Draw an arrow between two node centres, clipped to their rectangles."""
    dx = end.x() - start.x()
    dy = end.y() - start.y()
    length = max((dx * dx + dy * dy) ** 0.5, 1.0)
    ux, uy = dx / length, dy / length

    def boundary_distance(hw: float, hh: float, vx: float, vy: float) -> float:
        candidates = []
        if abs(vx) > 1e-9:
            candidates.append(hw / abs(vx))
        if abs(vy) > 1e-9:
            candidates.append(hh / abs(vy))
        return min(candidates) if candidates else 0.0

    sx = boundary_distance(start_size[0] / 2, start_size[1] / 2, ux, uy)
    ex = boundary_distance(end_size[0] / 2, end_size[1] / 2, ux, uy)

    p1 = QPointF(start.x() + ux * sx, start.y() + uy * sx)
    p2 = QPointF(end.x() - ux * (ex + 4), end.y() - uy * (ex + 4))

    pen = QPen(COLORS["edge"], 2.0)
    scene.addLine(p1.x(), p1.y(), p2.x(), p2.y(), pen)

    arrow_length = 10.0
    arrow_width = 5.5
    base = QPointF(p2.x() - ux * arrow_length, p2.y() - uy * arrow_length)
    perpendicular = QPointF(-uy * arrow_width, ux * arrow_width)
    triangle = QPolygonF(
        [
            p2,
            QPointF(base.x() + perpendicular.x(), base.y() + perpendicular.y()),
            QPointF(base.x() - perpendicular.x(), base.y() - perpendicular.y()),
        ]
    )
    scene.addPolygon(
        triangle,
        QPen(COLORS["edge"], 1.0),
        QBrush(COLORS["edge"]),
    )

    if label:
        middle = QPointF((p1.x() + p2.x()) / 2, (p1.y() + p2.y()) / 2)
        label_item = scene.addText(label, QFont("Arial", 8, QFont.Weight.Bold))
        label_item.setDefaultTextColor(COLORS["muted"])
        label_item.setPos(middle.x() + 4, middle.y() - 15)


def _draw_node(
    scene: QGraphicsScene,
    node: dict[str, Any],
    centre: QPointF,
    focus_id: str | None = None,
    forward_kind: str | None = None,
) -> None:
    width, height = _node_geometry(node)
    rect = QRectF(
        centre.x() - width / 2,
        centre.y() - height / 2,
        width,
        height,
    )

    if node.get("id") == focus_id:
        fill, border = COLORS["focus"], COLORS["focus_border"]
        border_width = 3.2
    elif forward_kind == "rule" or node.get("kind") == "rule":
        fill, border = COLORS["rule"], COLORS["rule_border"]
        border_width = 2.0
    elif node.get("status") is True or forward_kind == "derived":
        fill, border = COLORS["true"], COLORS["true_border"]
        border_width = 2.2
    elif node.get("status") is False:
        fill, border = COLORS["false"], COLORS["false_border"]
        border_width = 1.8
    else:
        fill, border = COLORS["fact"], COLORS["fact_border"]
        border_width = 1.7

    # QGraphicsScene has addRect()/addPath(), but no addRoundedRect().
    # Use a QPainterPath to create a rounded rectangle graphics item.
    rounded_rect = QPainterPath()
    rounded_rect.addRoundedRect(rect, 12, 12)
    scene.addPath(
        rounded_rect,
        QPen(border, border_width),
        QBrush(fill),
    )

    label = node.get("label", "")
    detail = node.get("detail", "")
    if node.get("kind") == "goal":
        status_text = "PROVED" if node.get("status") else "NOT PROVED"
        if node.get("status") is None:
            status_text = "PENDING"
        display = f"{label}\n{status_text}"
    elif detail:
        display = f"{label}\n{detail}"
    else:
        display = label

    text_item = scene.addText(display, QFont("Arial", 9, QFont.Weight.DemiBold))
    text_item.setDefaultTextColor(COLORS["text"])
    text_item.setTextWidth(width - 16)
    text_item.setPos(rect.left() + 8, rect.top() + 8)

    # Centre the text block within the node rectangle.
    text_rect = text_item.boundingRect()
    text_item.setPos(
        rect.center().x() - text_rect.width() / 2,
        rect.center().y() - text_rect.height() / 2,
    )


# ---------------------------------------------------------------------------
# Main application window
# ---------------------------------------------------------------------------

class ChainingLab(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Chaining Lab | Forward & Backward Inference")
        self.resize(1480, 940)
        self.setMinimumSize(1120, 760)

        self.symptom_checks: dict[str, QCheckBox] = {}
        self.forward_steps: list[dict[str, Any]] = []
        self.forward_levels: dict[str, int] = {}
        self.forward_cursor = 0

        self.backward_root: dict[str, Any] | None = None
        self.backward_events: list[dict[str, str]] = []
        self.backward_cursor = 0
        self.backward_target = "flu"

        self._build_ui()
        self._load_preset(
            {"fever", "cough", "body_aches"},
            rebuild=False,
        )
        self._rebuild_current_mode()

    # ----- UI construction -------------------------------------------------

    def _build_ui(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)
        root_layout = QVBoxLayout(central)
        root_layout.setContentsMargins(18, 16, 18, 16)
        root_layout.setSpacing(12)

        heading = QHBoxLayout()
        title_block = QVBoxLayout()
        title = QLabel("CHAINING LAB")
        title.setObjectName("AppTitle")
        subtitle = QLabel(
            "Interactive rule-based inference  •  Forward chaining  •  Backward chaining"
        )
        subtitle.setObjectName("AppSubtitle")
        title_block.addWidget(title)
        title_block.addWidget(subtitle)
        heading.addLayout(title_block)
        heading.addStretch()
        self.mode_badge = QLabel("FORWARD INFERENCE")
        self.mode_badge.setObjectName("ModeBadge")
        heading.addWidget(self.mode_badge, alignment=Qt.AlignmentFlag.AlignVCenter)
        root_layout.addLayout(heading)

        body = QHBoxLayout()
        body.setSpacing(14)
        root_layout.addLayout(body, 1)

        # Left controls
        left_panel = QWidget()
        left_panel.setFixedWidth(345)
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(10)

        intro = QLabel(
            "Choose observed symptoms, select an inference strategy, "
            "then step through the rule engine."
        )
        intro.setWordWrap(True)
        intro.setObjectName("IntroText")
        left_layout.addWidget(intro)

        symptoms_group = QGroupBox("1  |  Observed symptoms")
        symptoms_layout = QGridLayout(symptoms_group)
        symptoms_layout.setHorizontalSpacing(14)
        symptoms_layout.setVerticalSpacing(7)

        symptom_items = list(SYMPTOMS.items())
        for index, (key, label) in enumerate(symptom_items):
            checkbox = QCheckBox(label)
            checkbox.setObjectName("SymptomCheck")
            checkbox.stateChanged.connect(self._inputs_changed)
            self.symptom_checks[key] = checkbox
            symptoms_layout.addWidget(checkbox, index // 2, index % 2)

        left_layout.addWidget(symptoms_group)

        presets_group = QGroupBox("Quick examples")
        presets_layout = QGridLayout(presets_group)
        preset_specs = [
            ("Flu-like", {"fever", "cough", "body_aches", "chills"}),
            ("Common cold", {"sneezing", "runny_nose", "sore_throat"}),
            ("Allergy", {"sneezing", "runny_nose", "itchy_eyes"}),
            ("Strep pattern", {"fever", "sore_throat", "swollen_nodes"}),
        ]
        for index, (label, facts) in enumerate(preset_specs):
            button = QPushButton(label)
            button.setObjectName("PresetButton")
            button.clicked.connect(
                lambda checked=False, selected=facts: self._load_preset(selected)
            )
            presets_layout.addWidget(button, index // 2, index % 2)

        clear_button = QPushButton("Clear symptoms")
        clear_button.setObjectName("QuietButton")
        clear_button.clicked.connect(lambda: self._load_preset(set()))
        presets_layout.addWidget(clear_button, 2, 0, 1, 2)
        left_layout.addWidget(presets_group)

        mode_group = QGroupBox("2  |  Inference strategy")
        mode_layout = QVBoxLayout(mode_group)
        self.mode_combo = QComboBox()
        self.mode_combo.addItems(["Forward chaining", "Backward chaining"])
        self.mode_combo.currentIndexChanged.connect(self._mode_changed)
        mode_layout.addWidget(QLabel("Select the reasoning direction:"))
        mode_layout.addWidget(self.mode_combo)

        self.target_combo = QComboBox()
        for key, label in DISEASES.items():
            self.target_combo.addItem(label, key)
        self.target_combo.currentIndexChanged.connect(self._target_changed)
        mode_layout.addWidget(QLabel("Backward-chaining goal:"))
        mode_layout.addWidget(self.target_combo)
        left_layout.addWidget(mode_group)

        actions_group = QGroupBox("3  |  Execute")
        actions_layout = QGridLayout(actions_group)
        self.run_button = QPushButton("Run all")
        self.run_button.setObjectName("PrimaryButton")
        self.run_button.clicked.connect(self._run_all)
        self.step_button = QPushButton("Next step  →")
        self.step_button.setObjectName("SecondaryButton")
        self.step_button.clicked.connect(self._next_step)
        self.reset_button = QPushButton("Reset steps")
        self.reset_button.setObjectName("QuietButton")
        self.reset_button.clicked.connect(self._reset_steps)
        actions_layout.addWidget(self.run_button, 0, 0)
        actions_layout.addWidget(self.step_button, 0, 1)
        actions_layout.addWidget(self.reset_button, 1, 0, 1, 2)
        left_layout.addWidget(actions_group)

        note = QLabel(
            "Educational model only. These deliberately simplified rules do not "
            "represent validated medical criteria and must not be used for diagnosis."
        )
        note.setWordWrap(True)
        note.setObjectName("SafetyNote")
        left_layout.addWidget(note)
        left_layout.addStretch()

        # Right diagram and explanation area
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(10)

        diagram_header = QHBoxLayout()
        self.diagram_title = QLabel("Forward-chaining proof graph")
        self.diagram_title.setObjectName("SectionTitle")
        self.status_label = QLabel("Ready")
        self.status_label.setObjectName("StatusPill")
        diagram_header.addWidget(self.diagram_title)
        diagram_header.addStretch()
        diagram_header.addWidget(self.status_label)
        right_layout.addLayout(diagram_header)

        self.scene = QGraphicsScene(self)
        self.diagram_view = DiagramView()
        self.diagram_view.setScene(self.scene)
        self.diagram_view.setMinimumHeight(450)
        right_layout.addWidget(self.diagram_view, 3)

        lower_splitter = QSplitter(Qt.Orientation.Horizontal)
        lower_splitter.setChildrenCollapsible(False)

        trace_group = QGroupBox("Inference trace")
        trace_layout = QVBoxLayout(trace_group)
        self.trace_text = QTextEdit()
        self.trace_text.setReadOnly(True)
        self.trace_text.setPlaceholderText("Inference events will appear here.")
        trace_layout.addWidget(self.trace_text)
        lower_splitter.addWidget(trace_group)

        memory_group = QGroupBox("Working memory / result")
        memory_layout = QVBoxLayout(memory_group)
        self.memory_text = QTextEdit()
        self.memory_text.setReadOnly(True)
        memory_layout.addWidget(self.memory_text)
        lower_splitter.addWidget(memory_group)
        lower_splitter.setSizes([540, 400])
        right_layout.addWidget(lower_splitter, 2)

        body.addWidget(left_panel)
        body.addWidget(right_panel, 1)

        self.setStatusBarMessage(
            "Tip: use the mouse wheel to zoom the diagram and drag to pan."
        )
        self._apply_styles()

    def setStatusBarMessage(self, message: str) -> None:
        self.statusBar().showMessage(message)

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
                font-size: 23pt;
                font-weight: 800;
                letter-spacing: 1px;
            }
            QLabel#AppSubtitle {
                color: #66788F;
                font-size: 9.5pt;
            }
            QLabel#ModeBadge {
                background: #E5EEF9;
                color: #245B99;
                border: 1px solid #C7D9EE;
                border-radius: 12px;
                padding: 8px 13px;
                font-size: 8.5pt;
                font-weight: 800;
            }
            QLabel#IntroText {
                color: #52657C;
                background: #EDF3FA;
                border-left: 4px solid #4F83C2;
                border-radius: 7px;
                padding: 10px;
            }
            QLabel#SectionTitle {
                font-size: 13pt;
                font-weight: 750;
                color: #1B3554;
            }
            QLabel#StatusPill {
                background: #EAF2FC;
                color: #275E9D;
                border: 1px solid #CDDCF0;
                border-radius: 11px;
                padding: 6px 10px;
                font-size: 8.5pt;
                font-weight: 700;
            }
            QGroupBox {
                background: #FFFFFF;
                border: 1px solid #DCE4EE;
                border-radius: 10px;
                margin-top: 10px;
                padding: 12px 10px 10px 10px;
                font-weight: 750;
                color: #29415E;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 11px;
                padding: 0 5px;
            }
            QCheckBox {
                spacing: 6px;
                color: #304760;
                padding: 3px 0;
            }
            QCheckBox::indicator {
                width: 17px;
                height: 17px;
            }
            QComboBox {
                background: #FFFFFF;
                border: 1px solid #CDD8E5;
                border-radius: 6px;
                padding: 7px 9px;
                min-height: 22px;
            }
            QPushButton {
                border: 0;
                border-radius: 7px;
                padding: 9px 11px;
                font-weight: 700;
            }
            QPushButton#PrimaryButton {
                background: #245F9F;
                color: white;
            }
            QPushButton#PrimaryButton:hover { background: #1C4D83; }
            QPushButton#SecondaryButton {
                background: #DCEBFA;
                color: #1D568F;
                border: 1px solid #C2D9F1;
            }
            QPushButton#SecondaryButton:hover { background: #CDE0F5; }
            QPushButton#PresetButton {
                background: #EDF3FA;
                color: #294D73;
                border: 1px solid #D6E2EF;
            }
            QPushButton#PresetButton:hover { background: #E0EBF7; }
            QPushButton#QuietButton {
                background: #F2F4F7;
                color: #53657A;
                border: 1px solid #E0E5EC;
            }
            QPushButton#QuietButton:hover { background: #E8EDF3; }
            QLabel#SafetyNote {
                background: #FFF6E5;
                color: #76531D;
                border: 1px solid #F0D9A9;
                border-radius: 8px;
                padding: 10px;
                font-size: 8.5pt;
            }
            QTextEdit {
                background: #FFFFFF;
                border: 1px solid #E0E7EF;
                border-radius: 7px;
                padding: 7px;
                color: #30445C;
                selection-background-color: #CFE2F8;
            }
            QStatusBar {
                color: #6B7E93;
                background: #F7F9FC;
            }
            """
        )

    # ----- Input handling --------------------------------------------------

    def _selected_symptoms(self) -> set[str]:
        return {
            key
            for key, checkbox in self.symptom_checks.items()
            if checkbox.isChecked()
        }

    def _load_preset(self, selected: set[str], rebuild: bool = True) -> None:
        for key, checkbox in self.symptom_checks.items():
            checkbox.blockSignals(True)
            checkbox.setChecked(key in selected)
            checkbox.blockSignals(False)

        if rebuild:
            self._rebuild_current_mode()

    def _inputs_changed(self, _state: int = 0) -> None:
        self._rebuild_current_mode()

    def _mode_changed(self, _index: int) -> None:
        self._rebuild_current_mode()

    def _target_changed(self, _index: int) -> None:
        if self.mode_combo.currentIndex() == 1:
            self._rebuild_current_mode()

    def _selected_target(self) -> str:
        return str(self.target_combo.currentData())

    def _rebuild_current_mode(self) -> None:
        if self.mode_combo.currentIndex() == 0:
            self.mode_badge.setText("FORWARD INFERENCE")
            self.diagram_title.setText("Forward-chaining derivation graph")
            self.forward_steps, self.forward_levels = make_forward_plan(
                self._selected_symptoms()
            )
            self.forward_cursor = 0
            self._render_forward()
        else:
            self.mode_badge.setText("BACKWARD INFERENCE")
            self.diagram_title.setText("Backward-chaining AND–OR proof tree")
            self.backward_target = self._selected_target()
            self.backward_root, self.backward_events = make_backward_proof(
                self.backward_target,
                self._selected_symptoms(),
            )
            self.backward_cursor = 0
            self._render_backward()

    # ----- Execution controls ---------------------------------------------

    def _run_all(self) -> None:
        if self.mode_combo.currentIndex() == 0:
            self.forward_cursor = len(self.forward_steps)
            self._render_forward()
        else:
            self.backward_cursor = len(self.backward_events)
            self._render_backward()

    def _next_step(self) -> None:
        if self.mode_combo.currentIndex() == 0:
            if self.forward_cursor < len(self.forward_steps):
                self.forward_cursor += 1
            self._render_forward()
        else:
            if self.backward_cursor < len(self.backward_events):
                self.backward_cursor += 1
            self._render_backward()

    def _reset_steps(self) -> None:
        if self.mode_combo.currentIndex() == 0:
            self.forward_cursor = 0
            self._render_forward()
        else:
            self.backward_cursor = 0
            self._render_backward()

    # ----- Forward diagram -------------------------------------------------

    def _render_forward(self) -> None:
        initial = self._selected_symptoms()
        visible_steps = self.forward_steps[: self.forward_cursor]

        visible_facts = set(initial)
        levels = {fact: 0 for fact in initial}
        for step in visible_steps:
            visible_facts.add(step["fact"])
            levels[step["fact"]] = step["level"]

        self.scene.clear()
        if not visible_facts:
            self.scene.addText(
                "Select one or more symptoms to populate the working memory.",
                QFont("Arial", 13),
            ).setPos(70, 70)
            self.scene.setSceneRect(0, 0, 800, 250)
        else:
            self._draw_forward_graph(visible_facts, levels, visible_steps)

        shown = len(visible_steps)
        total = len(self.forward_steps)
        self.status_label.setText(f"{shown} / {total} rule firings shown")

        if total == 0:
            self.trace_text.setPlainText(
                "No rule can fire with the current symptom facts.\n"
                "Try a preset or select additional symptoms."
            )
        else:
            trace_lines = [
                "INITIAL WORKING MEMORY",
                "  " + ", ".join(pretty(f) for f in sorted(initial)),
                "",
                "FORWARD-CHAINING AGENDA",
            ]
            if not visible_steps:
                trace_lines.append("  Ready. Press “Next step” or “Run all”.")
            for index, step in enumerate(visible_steps, start=1):
                rule = step["rule"]
                premises = " AND ".join(pretty(p) for p in rule.premises)
                trace_lines.append(
                    f"  {index}. {rule.rule_id}: {premises} → {pretty(rule.conclusion)}"
                )
                trace_lines.append(f"     INFER: {pretty(step['fact'])}")
            if shown == total and total:
                trace_lines.extend(["", "STOP: No additional rule can add a new fact."])
            self.trace_text.setPlainText("\n".join(trace_lines))

        inferred = visible_facts - initial
        diagnosis_result = disease_match_result(visible_facts)
        memory_lines = [
            f"Known facts: {len(visible_facts)}",
            f"Newly inferred facts: {len(inferred)}",
            "",
            "WORKING MEMORY",
        ]
        memory_lines.extend(
            f"  ✓ {pretty(f)}"
            for f in sorted(visible_facts, key=lambda x: (levels.get(x, 0), x))
        )
        memory_lines.extend(["", "MATCHED DISEASE PATTERNS"])
        if isinstance(diagnosis_result, str):
            memory_lines.append(f"  {diagnosis_result}")
        else:
            memory_lines.extend(f"  • {disease}" for disease in diagnosis_result)
        memory_lines.extend(
            [
                "",
                "Interpretation: a condition appears only when the rule engine "
                "derives its predicate. This is not a probability or clinical result.",
            ]
        )
        self.memory_text.setPlainText("\n".join(memory_lines))

    def _draw_forward_graph(
        self,
        facts: set[str],
        levels: dict[str, int],
        visible_steps: list[dict[str, Any]],
    ) -> None:
        grouped: dict[int, list[str]] = {}
        for fact in facts:
            grouped.setdefault(levels.get(fact, 0), []).append(fact)

        max_layer = max(grouped) if grouped else 0
        width = max(1000.0, max((len(v) for v in grouped.values()), default=1) * 205.0 + 100)
        y_by_layer = {
            layer: 560.0 - layer * 190.0
            for layer in range(max_layer + 1)
        }

        positions: dict[str, QPointF] = {}
        node_sizes: dict[str, tuple[float, float]] = {}
        for layer, items in grouped.items():
            items.sort(key=lambda item: pretty(item))
            count = len(items)
            spacing = width / (count + 1)
            for index, fact in enumerate(items, start=1):
                positions[fact] = QPointF(spacing * index, y_by_layer[layer])
                node_sizes[fact] = (174.0, 66.0)

        rule_positions: dict[str, QPointF] = {}
        rule_sizes: dict[str, tuple[float, float]] = {}
        for step in visible_steps:
            rule = step["rule"]
            premise_points = [positions[p] for p in rule.premises if p in positions]
            if not premise_points or rule.conclusion not in positions:
                continue
            avg_x = sum(point.x() for point in premise_points) / len(premise_points)
            conclusion_point = positions[rule.conclusion]
            x = (avg_x + conclusion_point.x()) / 2
            y = conclusion_point.y() + 94
            rule_positions[rule.rule_id] = QPointF(x, y)
            rule_sizes[rule.rule_id] = (202.0, 80.0)

        # Edges first so the nodes sit above the connectors.
        for step in visible_steps:
            rule = step["rule"]
            rule_pos = rule_positions.get(rule.rule_id)
            if rule_pos is None:
                continue
            for premise in rule.premises:
                if premise in positions:
                    _draw_arrow(
                        self.scene,
                        positions[premise],
                        rule_pos,
                        node_sizes[premise],
                        rule_sizes[rule.rule_id],
                    )
            _draw_arrow(
                self.scene,
                rule_pos,
                positions[rule.conclusion],
                rule_sizes[rule.rule_id],
                node_sizes[rule.conclusion],
            )

        for fact, point in positions.items():
            is_derived = levels.get(fact, 0) > 0
            node = {
                "id": fact,
                "kind": "fact",
                "label": pretty(fact),
                "status": True,
            }
            _draw_node(
                self.scene,
                node,
                point,
                forward_kind="derived" if is_derived else "fact",
            )

        rule_by_id = {rule.rule_id: rule for rule in RULES}
        for rule_id, point in rule_positions.items():
            rule = rule_by_id[rule_id]
            node = {
                "id": rule_id,
                "kind": "rule",
                "label": f"{rule_id}  |  AND",
                "detail": " ∧ ".join(pretty(p) for p in rule.premises),
            }
            _draw_node(self.scene, node, point, forward_kind="rule")

        # Layer labels and a compact legend.
        for layer in range(max_layer + 1):
            label = "OBSERVED FACTS" if layer == 0 else f"DERIVATION LEVEL {layer}"
            label_item = self.scene.addText(label, QFont("Arial", 8, QFont.Weight.Bold))
            label_item.setDefaultTextColor(COLORS["muted"])
            label_item.setPos(18, y_by_layer[layer] + 43)

        legend = self.scene.addText(
            "Green = known / inferred fact     Amber = rule fired     "
            "Arrows = premise → rule → conclusion",
            QFont("Arial", 8),
        )
        legend.setDefaultTextColor(COLORS["muted"])
        legend.setPos(18, 18)

        highest_y = min(y_by_layer.values(), default=0)
        self.scene.setSceneRect(0, 0, width + 30, 680)
        self.diagram_view.reset_zoom()
        self.diagram_view.fitInView(
            self.scene.sceneRect(),
            Qt.AspectRatioMode.KeepAspectRatio,
        )

    # ----- Backward proof tree --------------------------------------------

    def _tree_leaf_count(self, node: dict[str, Any]) -> int:
        if not node["children"]:
            return 1
        return sum(self._tree_leaf_count(child) for child in node["children"])

    def _assign_tree_positions(
        self,
        node: dict[str, Any],
        depth: int,
        next_leaf: list[int],
        positions: dict[str, QPointF],
    ) -> tuple[float, float]:
        if not node["children"]:
            x = 150.0 + next_leaf[0] * 220.0
            next_leaf[0] += 1
        else:
            child_ranges = [
                self._assign_tree_positions(child, depth + 1, next_leaf, positions)
                for child in node["children"]
            ]
            x = (child_ranges[0][0] + child_ranges[-1][1]) / 2

        y = 92.0 + depth * 150.0
        positions[node["id"]] = QPointF(x, y)
        return x, x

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
        if self.backward_cursor:
            focus_id = self.backward_events[self.backward_cursor - 1]["node_id"]

        self._draw_backward_edges(self.backward_root, positions)
        self._draw_backward_nodes(self.backward_root, positions, focus_id)

        leaf_count = max(1, self._tree_leaf_count(self.backward_root))
        depth = self._tree_depth(self.backward_root)
        width = max(850.0, 300.0 + leaf_count * 220.0)
        height = 160.0 + depth * 150.0
        self.scene.setSceneRect(0, 0, width, height)
        self.diagram_view.reset_zoom()
        self.diagram_view.fitInView(
            self.scene.sceneRect(),
            Qt.AspectRatioMode.KeepAspectRatio,
        )

        passed = self.backward_root["status"]
        goal_label = pretty(self.backward_target)
        result = "PROVED" if passed else "NOT PROVED"
        self.status_label.setText(f"Goal: {result}")
        self.trace_text.setPlainText(self._backward_trace_text())

        selected = self._selected_symptoms()
        memory_lines = [
            f"QUERY: {goal_label}",
            f"RESULT: {result}",
            f"Proof events shown: {self.backward_cursor} / {len(self.backward_events)}",
            "",
            "KNOWN SYMPTOM FACTS",
        ]
        if selected:
            memory_lines.extend(f"  ✓ {pretty(f)}" for f in sorted(selected))
        else:
            memory_lines.append("  No symptoms supplied.")
        # Also evaluate the complete symptom combination against every disease
        # rule so the result panel reports a match/no-match consistently in
        # both inference modes.
        all_known_facts = set(selected)
        complete_steps, _ = make_forward_plan(set(selected))
        all_known_facts.update(step["fact"] for step in complete_steps)
        diagnosis_result = disease_match_result(all_known_facts)

        memory_lines.extend(["", "DISEASE COMBINATION RESULT"])
        if isinstance(diagnosis_result, str):
            memory_lines.append(f"  {diagnosis_result}")
        else:
            memory_lines.extend(
                f"  • {disease}" for disease in diagnosis_result
            )

        memory_lines.extend(
            [
                "",
                "HOW TO READ THE TREE",
                "  OR: any rule branch can prove a goal.",
                "  AND: every premise below a rule must be proved.",
                "  Green: proved. Red: unproved. Blue: current step.",
                "",
                "This result is a logical proof under the toy rule base, "
                "not a medical diagnosis.",
            ]
        )
        self.memory_text.setPlainText("\n".join(memory_lines))

    def _tree_depth(self, node: dict[str, Any]) -> int:
        if not node["children"]:
            return 0
        return 1 + max(self._tree_depth(child) for child in node["children"])

    def _draw_backward_edges(
        self,
        node: dict[str, Any],
        positions: dict[str, QPointF],
    ) -> None:
        parent_pos = positions[node["id"]]
        parent_size = _node_geometry(node)
        for child in node["children"]:
            child_pos = positions[child["id"]]
            child_size = _node_geometry(child)
            connector_label = "OR" if node["kind"] == "goal" else "AND"
            _draw_arrow(
                self.scene,
                parent_pos,
                child_pos,
                parent_size,
                child_size,
                connector_label,
            )
            self._draw_backward_edges(child, positions)

    def _draw_backward_nodes(
        self,
        node: dict[str, Any],
        positions: dict[str, QPointF],
        focus_id: str | None,
    ) -> None:
        _draw_node(
            self.scene,
            node,
            positions[node["id"]],
            focus_id=focus_id,
        )
        for child in node["children"]:
            self._draw_backward_nodes(child, positions, focus_id)

    def _backward_trace_text(self) -> str:
        if not self.backward_cursor:
            return (
                "BACKWARD-CHAINING QUERY\n"
                f"  Prove: {pretty(self.backward_target)}\n\n"
                "Ready. Press “Next step” to inspect the proof tree, "
                "or “Run all” to display the complete proof trace."
            )

        lines = [
            "BACKWARD-CHAINING QUERY",
            f"  Prove: {pretty(self.backward_target)}",
            "",
            "DEPTH-FIRST PROOF TRACE",
        ]
        for index, event in enumerate(
            self.backward_events[: self.backward_cursor],
            start=1,
        ):
            lines.append(f"  {index}. {event['message']}")
        if self.backward_cursor == len(self.backward_events):
            lines.extend(["", "STOP: The query has been fully evaluated."])
        return "\n".join(lines)


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("Chaining Lab")
    app.setOrganizationName("Educational AI Demonstrations")

    window = ChainingLab()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
