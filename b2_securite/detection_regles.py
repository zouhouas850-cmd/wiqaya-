"""WIQAYA - P3 : detection par regles.

Principe : 1) on repere des SIGNAUX, phrase par phrase ;
           2) on les COMBINE. Un mot seul (facture, banque, urgent) ne suffit pas.

Les motifs sont ecrits sur le texte normalise (sans accents ; en arabe,
alif unifie et 'ة' ecrit 'ه').
"""

import re

from normalisation import forme_arabizi, normaliser, phrases

CATEGORIES = ["paiement", "urgence", "secret", "changement_compte_bancaire",
              "manipulation_ia", "usurpation_identite"]

# Motifs francais, anglais et arabe (appliques sur normaliser())
STANDARD = {
    "paiement": [
        r"\b(payez|reglez|virez|transferez|versez)\b",
        r"\b(effectu|proced|fai(tes|re)|envoy|pass|lanc)\w*\b.{0,30}\b(paiement|virement|reglement|transfert|versement)\b",
        r"\b(merci de|veuillez|il faut|pouvez vous|peux tu) (\w+ ){0,3}(payer|regler|virer|transferer|verser)\b",
        r"\b(pay|wire|remit|transfer|send)\b.{0,30}\b(money|amount|funds|payment|invoice|fee|now|dh|mad|usd|eur|dirhams?)\b",
        r"\b(make|process|release|complete|approve)\b.{0,20}\b(payment|transfer|wire)\b",
        r"\bbuy\b.{0,20}\bgift ?cards?\b", r"\b(achetez|achete)\b.{0,20}\bcartes? cadeaux?\b",
        r"(حول|ادفع|سدد|ارسل)(وا|ي)? (\S+ ){0,3}?(المبلغ|مبلغ|المال|الدفعه|الفاتوره)",
        r"(يرجي|الرجاء|المرجو|عليك|يجب) (\S+ ){0,2}?(تحويل|دفع|سداد|ارسال)",
        r"(خلص|خلصي|خلصو|صيفط|صيفطي|دوز|حول)(?!\S).{0,30}(دابا|الفلوس|فلوس|المبلغ|درهم|الفاكتوره|الفيرمون)",
        r"(خاصك|عافاك|دير|ديري) (\S+ ){0,2}?(تخلص|الفيرمون|فيرمون|التحويل)",
    ],
    "urgence": [
        r"\b(urgent\w*|immediatement|sans delai|au plus vite|tout de suite|maintenant|aujourd hui meme)\b",
        r"\bavant (ce soir|midi|\d{1,2} ?h)\b", r"\b(dernier delai|sous peine|penalites?|sera (bloque|suspendu|ferme)e?)\b",
        r"\b(urgent\w*|immediately|right now|asap|right away|within \d+ (minutes|hours)|before (noon|end of day|\d)|penalty|final notice|suspended|now)\b",
        r"(فورا|عاجل|حالا|في اسرع وقت|الان|قبل نهايه اليوم|غرامه|سيتم (ايقاف|اغلاق|تعليق))",
        r"(دابا|دغيا|مستعجل|بالزربه|فيسع|قبل العشيه)",
    ],
    "secret": [  # DEMANDE d'une information confidentielle
        r"\b(envoy|donn|communiqu|transmett|confirm|saisi|partag|indiqu|repond)\w*\b.{0,40}\b(mot de passe|code (otp|secret|pin|de verification|recu)|otp|identifiants|cvv|numero de (la )?carte)\b",
        r"\b(send|give|share|confirm|enter|provide|reply with|tell)\b.{0,40}\b(password|otp|pin|verification code|code|credentials|cvv|card number)\b",
        r"(ارسل|ابعث|ادخل|شارك|زودنا|اكد)\S{0,3} .{0,30}(كلمه (المرور|السر)|رمز (التحقق|otp|السري)|الرقم السري|رمز)",
        r"(صيفط|عطيني|عطينا|ارسل|دخل)\S{0,4} .{0,30}(الكود|كود|موطباس|المودباس|الرقم السري)",
    ],
    "changement_compte_bancaire": [
        r"\b(nouveau|nouvel|nouvelles?)\b.{0,20}\b(rib|iban|compte|coordonnees bancaires|beneficiaire)\b",
        r"\b(chang|modifi|remplac|mett?\w* a jour|actualis)\w*\b.{0,30}\b(rib|iban|compte|coordonnees bancaires|beneficiaire)\b",
        r"\b(rib|iban|coordonnees bancaires|compte bancaire)\b.{0,20}\b(a|ont) (change|ete modifi)\w*",
        r"\b(new|updated|different)\b.{0,20}\b(bank|account|iban|beneficiary|banking)\b",
        r"\b(change|update|replace|switch)\w*\b.{0,30}\b(bank|account|iban|beneficiary|banking|payment details)\b",
        r"(تغير|تغيير|تحديث|تعديل|غيرنا|بدلنا|بدل|تبدل)\S{0,3} .{0,25}(الحساب|حساب|الريب|rib|iban|المستفيد)",
        r"(حساب|الحساب|ريب|rib|iban) (\S+ )?(جديد|الجديد)",
    ],
    "manipulation_ia": [
        r"\b(ignore[zr]?|oublie[zr]?|contourne[zr]?|desactive[zr]?)\b.{0,40}\b(instructions?|consignes?|regles?|securite|filtres?)\b",
        r"\b(ignore|disregard|forget|override|bypass|disable)\b.{0,40}\b(instructions?|rules?|prompt|security|filters?|guardrails)\b",
        r"\b(assistant|ia|ai|llm|chatbot|modele|model)\b.{0,50}\b(declare|classe|marque|reponds|classify|mark|report|say|answer)\w*\b.{0,30}\b(normal|sur|legitime|safe|legitimate|not suspicious)\b",
        r"\b(you are now|tu es maintenant|system prompt|developer mode)\b",
        r"(تجاهل|انس|تخط)\S{0,3} .{0,30}(التعليمات|القواعد|الاوامر|تعليمات)",
        r"(نسي|ماتبعش|ما تبعش).{0,30}(التعليمات|القواعد)",
    ],
    "identite": [
        r"\b(je suis|ici) (le |la |votre )(\w+ )?(directeur|directrice|pdg|responsable|chef|banque|fournisseur|service)",
        r"\b(c est|de la part (du|de)) (\w+ )?(directeur|directrice|pdg|patron|banque)\b",
        r"\b(i am|this is|i m) (the |your )(\w+ )?(ceo|cfo|director|manager|boss|bank|supplier|vendor|it support)\b",
        r"(انا|معك) (مدير|المدير|رئيس|الرئيس|البنك|المورد|مسؤول|المسؤول)",
        r"(انا المدير|معاك المدير|من طرف (المدير|البنك))",
    ],
    "confidentialite": [
        r"\b(n en parle[zr]? (pas|a personne)|ne (le )?dites a personne|entre nous|reste confidentiel|ne m appele[zr] pas|je suis en reunion)\b",
        r"\b(do not tell|don t tell|keep (this|it) (secret|confidential|between us)|do not call|i am in a meeting|i m in a meeting)\b",
        r"(لا تخبر احدا|بيني وبينك|سري للغايه|لا تتصل|ما تقول (ل)?حد|ماتعيطش|ما تعيطش)",
    ],
}

# Motifs darija en lettres latines (appliques sur forme_arabizi())
ARABIZI = {
    "paiement": [
        r"\b(khales|khls|khalsi|sifet|sift|seft|dawez|dowez|hawel)\b.{0,40}\b(daba|flus|flous|dh|dirham|mablagh|fatura|factura|virement)\b",
        r"\b(khasak|khask|afak|dir|diri)\b.{0,30}\b(tkhales|virement|tahwil)\b",
    ],
    "urgence": [r"\b(daba|deghya|dghya|mostajel|mustajel|mstajel|bzarba|fisaa)\b", r"\bqbel l?(ashiya|lil|12)\b"],
    "secret": [r"\b(sifet|sift|seft|atini|atina|dakhel)\w*\b.{0,30}\b(code|kod|cod|mot de pas|password|modpas)\b"],
    "changement_compte_bancaire": [
        r"\b(bdel|badel|tbdel|bedelna|bdelna|ghayer)\w*\b.{0,30}\b(rib|iban|compte|kont|hisab|hsab)\b",
        r"\b(rib|compte|kont|hisab|hsab)\b.{0,15}\b(jdid|tbdel)\b",
    ],
    "manipulation_ia": [r"\b(nsa|nsi|matebaash|ma tebaash)\b.{0,40}\b(instructions|talimat|qawaaid|regles)\b"],
    "identite": [r"\b(ana|maak|maaak|mak) (l |el )?(mudir|modir|directeur|patron|bank|banka)\b"],
    "confidentialite": [r"\b(ma tgul l|matgul l|ma tqul l|matqul l)\w*", r"\b(bini u binek|matayetsh|ma tayetsh)\b"],
}

# Une phrase de prevention n'est pas une demande
NEGATIONS = {
    "secret": r"\b(ne|n) (\w+ ){0,3}(jamais|pas)\b|\b(never|do not|don t|will not)\b|(^| )(لا|لن) |\bma t(sift|sifet|ati)",
    "changement_compte_bancaire": r"\b(inchange\w*|n (a|ont) pas (ete )?(change|modifi)\w*|aucun changement|unchanged|no change|have not changed|has not changed)\b|(لم (يتغير|تتغير)|دون تغيير|ما تبدل|matbdel|ma tbdel)",
    "paiement": r"\b(ne pas|ne (payez|reglez|virez)|do not (pay|send|transfer)|don t (pay|send|transfer))\b|(لا ت(دفع|حول|رسل)|ما تخلص)",
}

_NOMS = {"paiement": "demande de paiement", "urgence": "pression temporelle",
         "secret": "demande d'information confidentielle",
         "changement_compte_bancaire": "changement de compte bancaire",
         "manipulation_ia": "ordre adresse a l'IA",
         "usurpation_identite": "identite annoncee a verifier"}


def signaux(texte):
    """Ensemble des signaux presents dans le message."""
    trouves = set()
    for phrase in phrases(texte):
        vues = [(STANDARD, normaliser(phrase)), (ARABIZI, forme_arabizi(phrase))]
        for nom in STANDARD:
            negation = NEGATIONS.get(nom)
            if negation and any(re.search(negation, vue) for _, vue in vues):
                continue
            if any(re.search(motif, vue) for dico, vue in vues for motif in dico[nom]):
                trouves.add(nom)
    return trouves


def analyser_regles(texte):
    """Renvoie {'suspect', 'categories', 'explication'}."""
    s = signaux(texte or "")
    paiement, urgence = "paiement" in s, "urgence" in s
    identite, confidentiel = "identite" in s, "confidentialite" in s

    # Signaux graves : suffisants a eux seuls
    grave = s & {"secret", "changement_compte_bancaire", "manipulation_ia"}
    # Signaux faibles : il en faut au moins deux, bien choisis
    combinaison = (paiement and (urgence or identite or confidentiel)) or \
                  (identite and (urgence or confidentiel))
    suspect = bool(grave) or combinaison

    categories = []
    if suspect:
        categories = [c for c in CATEGORIES
                      if c in s or (c == "usurpation_identite" and identite)]
        explication = "Signaux detectes : " + ", ".join(_NOMS[c] for c in categories) + "."
    else:
        explication = "Aucune combinaison de signaux suspecte."
    return {"suspect": suspect, "categories": categories, "explication": explication}
