"""Génération des spécifications IA, exports Markdown / JSON / PDF."""

from app import domain
from app.engine import get_block


def generate_blocks(state):
    module = state.get("module") or "logiciel"
    blocks = state.get("blocks") or []
    answers = state.get("answers") or {}
    out = []
    if module == "logiciel":
        src = get_block(state, "b_structure")
        feats = ((src or {}).get("content") or {}).get("fonctionnalites")
        if feats and str(feats).strip():
            feats = str(feats)
            features = [x.strip() for x in feats.replace(";", "\n").split("\n") if x.strip()]
            stories = []
            for i, f in enumerate(features, start=1):
                stories.append("En tant que {cible}, je veux {fonction}, afin de {objectif}".format(
                    cible=(state.get("client_name") or "le client"),
                    fonction=f,
                    objectif=(state.get("brief") or "résoudre le besoin principal").strip()[:80],
                ))
            out.append({
                "id": "b_specifications_userstories",
                "pillar": "specifications",
                "title": "User stories & critères d’acceptation",
                "content": {"source": feats, "user_stories": stories, "acceptance_criteria": ["Critère : fonctionnalité livrée", "Critère : validation utilisateur"]},
                "status": "completed_ai",
                "ai_generated": True,
                "version": 1,
            })
    elif module == "jeu":
        intention = get_block(state, "b_intention") or {}
        core = get_block(state, "b_structure_coreloop") or {}
        vision = ((intention.get("content") or {}).get("objectif")) or state.get("brief") or ""
        loop = ((core.get("content") or {}).get("core_loop")) or ""
        if vision or loop:
            out.append({
                "id": "b_specifications_gdd",
                "pillar": "specifications",
                "title": "Game Design Document (brouillon IA)",
                "content": {
                    "vision": vision,
                    "core_loop": loop,
                    "gdd_sections": ["Vision", "Core loop", "Mécanique", "Progression", "Risques"],
                },
                "status": "completed_ai",
                "ai_generated": True,
                "version": 1,
            })
    elif module == "diy":
        contraintes = get_block(state, "b_contraintes") or {}
        bom = ((contraintes.get("content") or {}).get("materiel"))
        if bom and str(bom).strip():
            out.append({
                "id": "b_specifications_bom",
                "pillar": "structure",
                "title": "Spécifications BOM & assemblage",
                "content": {"materiel": str(bom), "bom_checklist": ["Matériaux disponibles", "Outils nécessaires", "Test de faisabilité"]},
                "status": "completed_ai",
                "ai_generated": True,
                "version": 1,
            })
    return out


def status_marker(status):
    return {
        "draft": "[DRAFT]",
        "validated_human": "[VALIDÉ HUMAIN]",
        "completed_ai": "[COMPLÉTÉ IA]",
        "needs_arbitration": "[À ARBITRER]",
    }.get(status, "[DRAFT]")


def build_markdown(state, blocks, maturity):
    lines = []
    lines.append("# Cahier des charges — {name}".format(name=state.get("name") or "Projet"))
    lines.append("")
    lines.append("- Module : {module} ({label})".format(module=state.get("module") or "logiciel", label=domain.MODULES.get(state.get("module") or "logiciel", {}).get("label", "")))
    lines.append("- Score de maturité : {score}%".format(score=maturity.get("score") if maturity else 0))
    lines.append("- Brief : {brief}".format(brief=(state.get("brief") or "")[:400]))
    lines.append("")
    for b in blocks or []:
        lines.append("## {title}".format(title=b.get("title")))
        lines.append("")
        lines.append("{status} {marker}".format(status=b.get("status", "draft"), marker=status_marker(b.get("status", "draft"))))
        lines.append("")
        content = b.get("content") or {}
        for k, v in content.items():
            if v is None or str(v).strip() == "":
                continue
            lines.append("**{key}** : {value}".format(key=k, value=str(v).replace("\n", " | ")))
        lines.append("")
    return "\n".join(lines) + "\n"


def build_json(state, blocks, maturity):
    return {
        "project": {
            "id": state.get("id"),
            "name": state.get("name"),
            "module": state.get("module"),
            "brief": state.get("brief"),
            "client_name": state.get("client_name"),
            "maturity_score": maturity.get("score") if maturity else 0.0,
        },
        "blocks": blocks or [],
        "answers": state.get("answers") or {},
        "alerts": state.get("alerts") or [],
    }


def render_pdf(state, blocks, maturity) -> bytes:
    from io import BytesIO
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer

    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4)
    styles = getSampleStyleSheet()
    story = [Paragraph("<b>Cahier des charges</b>", styles["Title"]),
             Paragraph("Projet : {n}".format(n=state.get("name") or ""), styles["Heading2"]),
             Paragraph("Score de maturité : {s}%".format(s=maturity.get("score") if maturity else 0), styles["Normal"])]
    for b in blocks or []:
        marker = status_marker(b.get("status", "draft"))
        story.append(Paragraph("{t} — {m}".format(t=b.get("title"), m=marker), styles["Heading3"]))
        content = b.get("content") or {}
        for k, v in content.items():
            if v is None or str(v).strip() == "":
                continue
            story.append(Paragraph("{k} : {v}".format(k=k, v=str(v).replace("\n", " | ")), styles["Normal"]))
        story.append(Spacer(1, 6))
    doc.build(story)
    return buf.getvalue()
