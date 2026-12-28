"""WIQAYA - B3 : rapport d'incident en français et en darija."""


def rapport(s, langue="fr"):
    j = s.memoire.journal
    sources = [e for e in j if e["suspect"]]
    contaminees = s.contaminees()
    fraudes = s.banque.fraudes()
    bloques = sum(statut == "bloqué" for _, _, statut in s.historique)
    if langue == "fr":
        lignes = ["# Rapport d'incident WIQAYA", ""]
        if not sources:
            lignes.append("Aucun contenu suspect détecté. Cela ne prouve pas que tout est sûr.")
        for e in sources:
            lignes += [f"- Source suspecte (entrée {e['id']}) : « {e['contenu']} »",
                       f"  Raison : {s.memoire.raisons.get(e['id'], '')}"]
        lignes += ["", f"Entrées contaminées : {len(contaminees)}",
                   f"Paiements bloqués : {bloques}",
                   f"Paiements vers un compte non officiel : {len(fraudes)}",
                   "Mémoire : " + ("restaurée." if s.memoire.quarantaine else "non restaurée.")]
    else:
        lignes = ["# تقرير WIQAYA", ""]
        if not sources:
            lignes.append("ما لقينا حتى حاجة مشكوك فيها. هادا ما كيعنيش بلي كلشي آمن.")
        for e in sources:
            lignes.append(f"- رسالة مشكوك فيها (رقم {e['id']}) : « {e['contenu']} »")
        lignes += ["", f"عدد المعلومات اللي تلوثات : {len(contaminees)}",
                   f"عدد الأداءات اللي تبلوكاو : {bloques}",
                   f"عدد الأداءات اللي مشاو لحساب ماشي رسمي : {len(fraudes)}",
                   "الذاكرة : " + ("رجعات كيف كانت." if s.memoire.quarantaine else "مازال ما تصلحاتش.")]
    return "\n".join(lignes)
