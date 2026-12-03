"""Moteur de maturation : réponses, maturité, incohérences, questions adaptatives."""

from app import domain


def load_state(project):
    return {
        "id": project.id,
        "name": project.name,
        "module": project.module or "logiciel",
        "brief": project.brief_raw or "",
        "client_name": project.client_name or "",
        "constraints": project.constraints_json or {},
        "answers": project.answers_json or {},
        "blocks": project.blocks_json or [],
        "alerts": project.alerts_json or [],
    }


def get_block(state, block_id):
    for b in state.get("blocks") or []:
        if b.get("id") == block_id:
            return b
    return None


def set_block_status(state, block_id, status):
    for b in state.get("blocks") or []:
        if b.get("id") == block_id:
            b["status"] = status
            return b
    return None


def apply_answer(state, qid, value):
    state["answers"] = state.get("answers") or {}
    state["answers"][qid] = value
    q = find_question(state, qid)
    if q:
        block = get_block(state, q.get("block_id"))
        if block is not None and q.get("field"):
            block["content"] = block.get("content") or {}
            block["content"][q["field"]] = value
    state["updated_at"] = "ok"
    return state


def find_question(state, qid):
    module = state.get("module") or "logiciel"
    bank = domain.MODULES.get(module, {}).get("questions") or []
    for q in bank:
        if q.get("qid") == qid:
            return q
    return None


def _is_answered(q, answers):
    v = answers.get(q.get("qid"))
    if v is None:
        return False
    if isinstance(v, (int, float)):
        return True
    return str(v).strip() != ""


def next_questions(state, limit=3):
    module = state.get("module") or "logiciel"
    bank = domain.MODULES.get(module, {}).get("questions") or []
    answered = state.get("answers") or {}
    candidates = [q for q in bank if _is_answered(q, answered)]
    unanswered = [q for q in bank if not _is_answered(q, answered)]

    def rank(q):
        try:
            return (domain.PILLARS.index(q.get("pillar") or "intention"), q.get("order", 0))
        except Exception:
            return (99, 0)

    ordered = sorted(unanswered, key=rank)
    return ordered[:limit]


def _block_filled(block, expected):
    if block is None:
        return False
    if block.get("status") not in ("validated_human", "completed_ai"):
        return False
    content = block.get("content") or {}
    for f in expected or []:
        v = content.get(f)
        if v is None or (isinstance(v, str) and v.strip() == ""):
            return False
    return True


def compute_maturity(state):
    module = state.get("module") or "logiciel"
    m = domain.MODULES.get(module, {})
    blocks = state.get("blocks") or []
    by_id = {b.get("id"): b for b in blocks}
    pillars = {}
    total_score = 0.0
    for b in m.get("blocks") or []:
        p = b.get("pillar")
        exp = b.get("fields") or []
        filled = _block_filled(by_id.get(b.get("id")), exp)
        pinfo = pillars.setdefault(p, {"total": 0, "filled": 0, "score": 0.0})
        pinfo["total"] += 1
        if filled:
            pinfo["filled"] += 1
    for p, info in pillars.items():
        info["score"] = round(info["filled"] / info["total"], 2) if info["total"] else 0.0
        total_score += domain.PILLAR_WEIGHTS.get(p, 0.0) * info["score"]
    return {
        "score": round(min(1.0, max(0.0, total_score)) * 100.0, 1),
        "pillars": pillars,
        "module": module,
        "blocks": blocks,
    }


def run_checks(state):
    alerts = list(state.get("alerts") or [])
    answers = state.get("answers") or {}
    module = state.get("module") or "logiciel"
    budget = answers.get("qid_contraintes_budget") or answers.get("qid_jeu_budget") or answers.get("qid_diy_budget")
    delai = answers.get("qid_contraintes_delai") or answers.get("qid_jeu_delai") or answers.get("qid_diy_delai")
    fonctionnalites = answers.get("q_structure_fonctionnalites") or answers.get("q_jeu_coreloop") or answers.get("q_diy_fonction")
    nb_items = 0
    if isinstance(fonctionnalites, str) and fonctionnalites.strip():
        nb_items = len([x for x in fonctionnalites.split("\n") if x.strip()]) + len([x for x in fonctionnalites.split(";") if x.strip()])
    if module == "jeu" and isinstance(budget, (int, float)) and budget > 0 and budget < 2000:
        alerts.append({"id": "al_tension_budget", "severity": "critical", "message": "Budget très bas pour une mécanique de jeu interactive.", "pillar": "structure"})
        set_block_status(state, "b_structure_coreloop", "needs_arbitration")
    if isinstance(delai, (int, float)) and isinstance(budget, (int, float)) and delai > 0 and budget > 0 and delai < 30 and nb_items > 3:
        alerts.append({"id": "al_tension_delai", "severity": "warning", "message": "Délais très court par rapport au périmètre détecté.", "pillar": "structure"})
    state["alerts"] = alerts
    return alerts
