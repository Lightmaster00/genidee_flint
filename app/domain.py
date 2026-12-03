"""Domaines, modules MVP et banque de questions adaptatives."""

PILLARS = ["intention", "contraintes", "structure", "risques", "specifications"]
PILLAR_WEIGHTS = {
    "intention": 0.2,
    "contraintes": 0.2,
    "structure": 0.2,
    "risques": 0.15,
    "specifications": 0.25,
}

BLOCK_STATUSES = ["draft", "validated_human", "completed_ai", "needs_arbitration"]


def new_block(bid, pillar, title, content=None, status="draft", ai_generated=False, version=1):
    return {
        "id": bid,
        "pillar": pillar,
        "title": title,
        "content": content or {},
        "status": status,
        "ai_generated": ai_generated,
        "version": version,
    }


def init_blocks(module):
    m = MODULES[module]
    blocks = []
    for b in m["blocks"]:
        blocks.append(new_block(b["id"], b["pillar"], b["title"], status="draft"))
    return blocks


def detect_domain(brief):
    t = (brief or "").lower()
    if any(k in t for k in ["jeu", "game", "vidéo", "video", "gaming", "level design", "scénario"]):
        return "jeu"
    if any(k in t for k in ["logiciel", "application", "saas", "software", "web", "mobile", "api", "site web"]):
        return "logiciel"
    if any(k in t for k in ["bricol", "bricolage", "diy", "fabric", "meca", "électron", "arduino", "imprimante", "3d", "robot"]):
        return "diy"
    if any(k in t for k in ["film", "movie", "série", "serie", "animation", "musique", "music", "podcast"]):
        return "audiovisuel"
    return None


MODULES = {
    "logiciel": {
        "label": "Application / Logiciel",
        "architecture": "Parcours critiques, entités de données, règles métier.",
        "blocks": [
            {"id": "b_intention_objectif", "pillar": "intention", "title": "Objectif & problème résolu", "fields": ["objectif"]},
            {"id": "b_intention_cible", "pillar": "intention", "title": "Cible & non-objectifs", "fields": ["public_cible", "non_objectifs"]},
            {"id": "b_contraintes", "pillar": "contraintes", "title": "Budget, délais & compétences", "fields": ["budget_max", "delai_jours", "competences"]},
            {"id": "b_structure", "pillar": "structure", "title": "Fonctionnalités / parcours critiques", "fields": ["fonctionnalites"]},
            {"id": "b_risques", "pillar": "risques", "title": "Règles & incertitudes", "fields": ["regles"]},
            {"id": "b_specifications", "pillar": "specifications", "title": "Livrables & critères de succès", "fields": ["livrables"]},
        ],
        "questions": [
            {"qid": "q_intention_objectif", "module": "logiciel", "pillar": "intention", "type": "textarea", "field": "objectif", "block_id": "b_intention_objectif", "title": "Quel est l’objectif principal et le problème que ce projet résout-il ?", "placeholder": "Ex. : une application qui aide les artisans à estimer et facturer leurs chantiers."},
            {"qid": "q_intention_cible", "module": "logiciel", "pillar": "intention", "type": "text", "field": "public_cible", "block_id": "b_intention_cible", "title": "Qui est la cible (clients finaux) et qu’est-ce qui n’est pas concerné ?", "placeholder": "Ex. : artisans indépendants, TPE ; hors périmètre : comptes clients B2B."},
            {"qid": "qid_contraintes_budget", "module": "logiciel", "pillar": "contraintes", "type": "number", "field": "budget_max", "block_id": "b_contraintes", "title": "Quel budget maximum (en €) ?"},
            {"qid": "qid_contraintes_delai", "module": "logiciel", "pillar": "contraintes", "type": "number", "field": "delai_jours", "block_id": "b_contraintes", "title": "Quel délai imparti (en jours) ?"},
            {"qid": "q_contraintes_competences", "module": "logiciel", "pillar": "contraintes", "type": "text", "field": "competences", "block_id": "b_contraintes", "title": "Quelles compétences / outils sont disponibles ?"},
            {"qid": "q_structure_fonctionnalites", "module": "logiciel", "pillar": "structure", "type": "textarea", "field": "fonctionnalites", "block_id": "b_structure", "title": "Quelles sont les fonctionnalités critiques / parcours prioritaires ?", "placeholder": "Ex. : création de devis, suivi de chantier, signature électronique."},
            {"qid": "q_risques_regles", "module": "logiciel", "pillar": "risques", "type": "textarea", "field": "regles", "block_id": "b_risques", "title": "Quelles sont les règles non négociables (légal, sécurité, technique) ?"},
            {"qid": "q_specifications_livrables", "module": "logiciel", "pillar": "specifications", "type": "textarea", "field": "livrables", "block_id": "b_specifications", "title": "Quels sont les livrables attendus et les critères de succès ?"},
        ],
    },
    "jeu": {
        "label": "Jeu Vidéo",
        "architecture": "Boucle de gameplay, mécanique centrale, progression.",
        "blocks": [
            {"id": "b_intention", "pillar": "intention", "title": "Objectif & émotion recherchée", "fields": ["objectif"]},
            {"id": "b_contraintes", "pillar": "contraintes", "title": "Budget & délais", "fields": ["budget_max", "delai_jours"]},
            {"id": "b_structure_coreloop", "pillar": "structure", "title": "Core loop", "fields": ["core_loop"]},
            {"id": "b_structure_mecanique", "pillar": "structure", "title": "Mécanique centrale", "fields": ["mecanique"]},
            {"id": "b_structure_progression", "pillar": "structure", "title": "Progression", "fields": ["progression"]},
            {"id": "b_risques", "pillar": "risques", "title": "Risques & invariants", "fields": ["regles"]},
            {"id": "b_specifications", "pillar": "specifications", "title": "Livrables & critères de succès", "fields": ["livrables"]},
        ],
        "questions": [
            {"qid": "q_jeu_objectif", "module": "jeu", "pillar": "intention", "type": "textarea", "field": "objectif", "block_id": "b_intention", "title": "Quel est l’objectif / l’émotion du jeu ?", "placeholder": "Ex. : émotion de solitude et de découverte en monde ouvert."},
            {"qid": "qid_jeu_budget", "module": "jeu", "pillar": "contraintes", "type": "number", "field": "budget_max", "block_id": "b_contraintes", "title": "Quel budget (en €) pour le développement ?"},
            {"qid": "qid_jeu_delai", "module": "jeu", "pillar": "contraintes", "type": "number", "field": "delai_jours", "block_id": "b_contraintes", "title": "Quel délai (en jours) ?"},
            {"qid": "q_jeu_coreloop", "module": "jeu", "pillar": "structure", "type": "textarea", "field": "core_loop", "block_id": "b_structure_coreloop", "title": "Décris la core loop du gameplay."},
            {"qid": "q_jeu_mecanique", "module": "jeu", "pillar": "structure", "type": "textarea", "field": "mecanique", "block_id": "b_structure_mecanique", "title": "Quelle est la mécanique centrale ?"},
            {"qid": "q_jeu_progression", "module": "jeu", "pillar": "structure", "type": "textarea", "field": "progression", "block_id": "b_structure_progression", "title": "Quelle est la progression / levelling prévue ?"},
            {"qid": "q_jeu_regles", "module": "jeu", "pillar": "risques", "type": "textarea", "field": "regles", "block_id": "b_risques", "title": "Quels sont les invariants / risques majeurs ?"},
            {"qid": "q_jeu_livrables", "module": "jeu", "pillar": "specifications", "type": "textarea", "field": "livrables", "block_id": "b_specifications", "title": "Quels sont les livrables attendus et les critères de succès ?"},
        ],
    },
    "diy": {
        "label": "DIY / Fabrication",
        "architecture": "Fonction physique, contraintes mécaniques / BOM.",
        "blocks": [
            {"id": "b_intention", "pillar": "intention", "title": "Objectif / besoin", "fields": ["objectif"]},
            {"id": "b_contraintes", "pillar": "contraintes", "title": "Budget & matériel / BOM", "fields": ["budget_max", "materiel"]},
            {"id": "b_structure", "pillar": "structure", "title": "Fonction & nomenclature", "fields": ["materiel", "fonction"]},
            {"id": "b_risques", "pillar": "risques", "title": "Risques & sécurité", "fields": ["regles"]},
            {"id": "b_specifications", "pillar": "specifications", "title": "Livrables & critères de succès", "fields": ["livrables"]},
        ],
        "questions": [
            {"qid": "q_diy_objectif", "module": "diy", "pillar": "intention", "type": "textarea", "field": "objectif", "block_id": "b_intention", "title": "Quel est l’objectif / le besoin derrière ce projet DIY ?", "placeholder": "Ex. : fabriquer un meuble sur mesure pour le salon."},
            {"qid": "qid_diy_budget", "module": "diy", "pillar": "contraintes", "type": "number", "field": "budget_max", "block_id": "b_contraintes", "title": "Quel budget (en €) ?"},
            {"qid": "q_diy_materiel", "module": "diy", "pillar": "contraintes", "type": "textarea", "field": "materiel", "block_id": "b_contraintes", "title": "Quelles matières / outils / BOM envisagés ?"},
            {"qid": "q_diy_fonction", "module": "diy", "pillar": "structure", "type": "textarea", "field": "fonction", "block_id": "b_structure", "title": "Quelle est la fonction / usage final recherché ?"},
            {"qid": "q_diy_regles", "module": "diy", "pillar": "risques", "type": "textarea", "field": "regles", "block_id": "b_risques", "title": "Quels sont les risques / règles de sécurité ou de conformité ?"},
            {"qid": "q_diy_livrables", "module": "diy", "pillar": "specifications", "type": "textarea", "field": "livrables", "block_id": "b_specifications", "title": "Quels sont les livrables attendus et les critères de succès ?"},
        ],
    },
}
