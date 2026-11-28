"""Controlli automatici sulle schede (studio/dati/*.json) rispetto al testo estratto dei PDF.

Uso: python -I valida.py [--report]
  - ogni titolo rilevato nel PDF (titoli.json) ha la sua scheda (stesso livello, stesso titolo, stessa pagina)
  - campi obbligatori presenti; collegamenti verso id esistenti
  - ogni citazione verbatim compare nel testo della pagina indicata (o a cavallo con la successiva)
  - numeri e nomi propri dei dettagli/risposte presenti nel testo del capitolo (altrimenti: da rivedere)
  - lunghezza delle risposte modello
Con --report scrive build/controlli.json (usato per verifica.md).
"""
import json, re, sys, pathlib, unicodedata

BUILD = pathlib.Path(__file__).resolve().parent
DATI = BUILD.parent / "dati"
FONTE = BUILD / "fonte"

LIVELLI = {"INTRO", "H1", "H2", "H3", "H4", "BOX", "NOTA", "VOCE"}
OBBL = ["id", "cap", "p", "liv", "titolo", "cos", "punti", "dettagli", "risposta", "domande", "link"]
PAROLE = {"VOCE": (40, 110), "NOTA": (50, 130)}  # default (70, 160)


def norm(s):
    s = unicodedata.normalize("NFKC", s)
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    s = s.replace("—", "-").replace("–", "-").replace(" ", " ")
    s = re.sub(r"-\s*\n\s*", "-", s)  # a capo dopo trattino
    s = re.sub(r"\s+", " ", s)
    return s.strip().lower()


def nospace(s):
    return re.sub(r"[\s\-]", "", norm(s))


def pagine(cap):
    out = {}
    for f in sorted(FONTE.glob(f"cap{cap}_p*.txt")):
        n = int(f.stem.split("_p")[1])
        out[n] = f.read_text(encoding="utf-8")
    return out


def carica():
    schede = []
    for f in sorted(DATI.glob("*.json")):
        for s in json.loads(f.read_text(encoding="utf-8")):
            s["_file"] = f.name
            schede.append(s)
    return schede


RADICI = {}


def prima_pagina(p):
    return int(str(p).split("-")[0])


def main():
    errori, avvisi, rivedere, termini = [], [], [], {}
    schede = carica()
    ids = {}
    for s in schede:
        if s.get("id") in ids:
            errori.append(f"id duplicato {s.get('id')}")
        ids[s.get("id")] = s
    testi = {"01": pagine("01"), "10": pagine("10")}
    tutto = {c: nospace("\n".join(v.values())) for c, v in testi.items()}
    tutto_sp = {c: norm("\n".join(v.values())) for c, v in testi.items()}

    # 1. copertura dell'inventario
    for cap in ("01", "10"):
        attesi = json.loads((FONTE / f"cap{cap}_titoli.json").read_text(encoding="utf-8"))
        mie = [s for s in schede if f"{int(s['cap']):02d}" == cap]
        for t in attesi:
            ok = False
            for s in mie:
                if s["liv"] != t["livello"] or prima_pagina(s["p"]) != t["pagina"]:
                    continue
                if t["livello"] == "NOTA" or nospace(s.get("titolo_pdf", s["titolo"])) == nospace(t["titolo"]):
                    ok = True
                    break
            if not ok:
                errori.append(f"cap{cap} p{t['pagina']} {t['livello']} '{t['titolo']}': nessuna scheda")
        n_note = sum(1 for t in attesi if t["livello"] == "NOTA")
        n_note_schede = sum(1 for s in mie if s["liv"] == "NOTA")
        if n_note != n_note_schede:
            errori.append(f"cap{cap}: {n_note} box NOTE/WARNING nel PDF, {n_note_schede} schede NOTA")

    # 2. campi, collegamenti, citazioni, numeri
    for s in schede:
        sid = s.get("id", "?")
        for k in OBBL:
            if k not in s or s[k] in ("", [], None):
                errori.append(f"{sid}: manca '{k}'")
        if s.get("liv") not in LIVELLI:
            errori.append(f"{sid}: livello '{s.get('liv')}' sconosciuto")
        if s.get("padre") and s["padre"] not in ids:
            errori.append(f"{sid}: padre '{s['padre']}' inesistente")
        nd = len(s.get("domande", []))
        if not 2 <= nd <= 3:
            errori.append(f"{sid}: {nd} domande (servono 2-3)")
        for l in s.get("link", []):
            if l.get("id") not in ids:
                errori.append(f"{sid}: collegamento a id inesistente '{l.get('id')}'")
            if "dich" not in l:
                errori.append(f"{sid}: collegamento senza 'dich' (dichiarato/proposto)")
        lo, hi = PAROLE.get(s.get("liv"), (70, 160))
        nw = len(s.get("risposta", "").split())
        if not lo <= nw <= hi:
            avvisi.append(f"{sid}: risposta di {nw} parole (atteso {lo}-{hi})")
        cap = f"{int(s['cap']):02d}"
        pp = testi[cap]
        for d in s.get("dettagli", []):
            q, p = d.get("q", ""), d.get("p")
            if not q or not p:
                errori.append(f"{sid}: dettaglio senza citazione/pagina: {d.get('t','')[:50]}")
                continue
            finestra = pp.get(p, "") + "\n" + pp.get(p + 1, "")
            if nospace(q) not in nospace(finestra):
                errori.append(f"{sid}: citazione non trovata a p{p}: «{q[:70]}»")
        # numeri e nomi propri nei campi "di fatto"
        campi = [d.get("t", "") for d in s.get("dettagli", [])] + [s.get("risposta", "")] + s.get("punti", [])
        campi += [x.get("r", "") for x in s.get("domande", [])]
        for e in s.get("elenchi", []):
            campi += e.get("voci", [])
        testo_fatti = " ".join(campi)
        # numeri: cercati solo nelle pagine della scheda (±1) e in quelle delle sue citazioni, con confini di cifra
        pg = set()
        a, _, b = str(s["p"]).partition("-")
        pg |= set(range(int(a) - 1, int(b or a) + 2))
        pg |= {d.get("p") for d in s.get("dettagli", [])} | {e.get("p") for e in s.get("elenchi", [])}
        pg |= {max(pp), max(pp) - 1}  # le note a piè di pagina stanno nell'ultima pagina
        locale = norm(" ".join(pp.get(n, "") for n in sorted(x for x in pg if x)))
        for num in set(re.findall(r"\d+(?:[.,]\d+)*", testo_fatti)):
            if num.isdigit() and len(num) == 1:
                continue
            if not re.search(r"(?<![\d.,])" + re.escape(num) + r"(?![\d]|[.,]\d)", locale):
                rivedere.append(f"{sid}: numero '{num}' non trovato nelle pagine {sorted(x for x in pg if x)}")
        # termini: parole di 6+ lettere dei campi non citati, assenti dal capitolo (confronto per radice di 5 lettere)
        radici = RADICI.setdefault(cap, {w[:5] for w in re.findall(r"[a-zàèéìòù]{5,}", tutto_sp[cap])})
        for w in set(re.findall(r"[a-zàèéìòù]{6,}", norm(testo_fatti + " " + s.get("cos", "")))):
            if w[:5] not in radici:
                termini.setdefault(w, []).append(sid)
        for nome in set(re.findall(r"(?<![.!?]\s)(?<!^)\b([A-Z][A-Za-z0-9\-]+(?:\s[A-Z][A-Za-z0-9\-]+)*)", testo_fatti)):
            if len(nome) < 3:
                continue
            if norm(nome) not in tutto_sp[cap] and nospace(nome) not in tutto[cap]:
                rivedere.append(f"{sid}: nome '{nome}' non trovato nel cap. {int(cap)}")

    for w, quali in sorted(termini.items()):
        rivedere.append(f"termine '{w}' non presente nel capitolo: {', '.join(sorted(set(quali)))}")
    for e in errori:
        print("ERRORE ", e)
    for a in avvisi:
        print("AVVISO ", a)
    for r in sorted(set(rivedere)):
        print("RIVEDI ", r)
    print(f"\n{len(schede)} schede · {len(errori)} errori · {len(avvisi)} avvisi · {len(set(rivedere))} da rivedere")
    if "--report" in sys.argv:
        (BUILD / "controlli.json").write_text(json.dumps(
            {"schede": len(schede), "errori": errori, "avvisi": avvisi, "rivedere": sorted(set(rivedere)),
             "aggiunte": [{"id": s["id"], "titolo": s["titolo"], "testo": a} for s in schede for a in s.get("aggiunte", [])],
             "note_testo": [{"id": s["id"], "titolo": s["titolo"], "testo": a} for s in schede for a in s.get("note_testo", [])],
             "proposti": [{"da": s["id"], "a": l["id"], "perche": l.get("perche", "")} for s in schede for l in s.get("link", []) if not l.get("dich")]},
            ensure_ascii=False, indent=1), encoding="utf-8")
    sys.exit(1 if errori else 0)


if __name__ == "__main__":
    main()
