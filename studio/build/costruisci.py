"""Genera interrogazione.html e le pagine di ripasso dai JSON in studio/dati.

Uso: python -I costruisci.py
"""
import json, pathlib, html

BUILD = pathlib.Path(__file__).resolve().parent
STUDIO = BUILD.parent
DATI = STUDIO / "dati"


def carica():
    out = []
    for f in sorted(DATI.glob("*.json")):
        out += json.loads(f.read_text(encoding="utf-8"))
    return out


def numera(schede):
    """Numero d'indice nell'ordine dell'albero (es. 1.2.3)."""
    figli = {}
    for s in schede:
        figli.setdefault(s.get("padre"), []).append(s)
    num = {}
    for cap in (1, 10):
        radici = [s for s in figli.get(None, []) if s["cap"] == cap]
        def visita(s, pref):
            num[s["id"]] = pref
            for i, f in enumerate(figli.get(s["id"], []), 1):
                visita(f, f"{pref}.{i}")
        i = 0
        for r in radici:
            if r["liv"] == "INTRO":
                num[r["id"]] = f"{cap}.0"
                for j, f in enumerate(figli.get(r["id"], []), 1):
                    visita(f, f"{cap}.0.{j}")
            else:
                i += 1
                visita(r, f"{cap}.{i}")
    return num


def ordine(schede):
    figli = {}
    for s in schede:
        figli.setdefault(s.get("padre"), []).append(s)
    out = []
    def visita(s, prof):
        out.append((s, prof))
        for f in figli.get(s["id"], []):
            visita(f, prof + 1)
    for cap in (1, 10):
        for r in [s for s in figli.get(None, []) if s["cap"] == cap]:
            visita(r, 0)
    return out


def main():
    schede = carica()
    num = numera(schede)
    ordinate = [s for s, _ in ordine(schede)]
    prof = {s["id"]: p for s, p in ordine(schede)}
    for s in ordinate:
        s["n"] = num[s["id"]]
        s["prof"] = prof[s["id"]]
    dati = json.dumps(ordinate, ensure_ascii=False).replace("</", "<\\/")
    tpl = (BUILD / "modello.html").read_text(encoding="utf-8")
    (STUDIO / "interrogazione.html").write_text(tpl.replace("/*__DATI__*/[]", dati), encoding="utf-8")

    titoli = {s["id"]: s for s in ordinate}
    for cap, nome in ((1, "Capitolo 1 · Introduzione alla costruzione di applicazioni di IA con modelli di base"),
                      (10, "Capitolo 10 · Architettura dell'ingegneria dell'IA e feedback degli utenti")):
        righe = []
        for s, p in ordine(schede):
            if s["cap"] != cap:
                continue
            cos = s["cos"].split(". ")[0].rstrip(".")
            if len(cos) > 150:
                cos = cos[:147].rsplit(" ", 1)[0] + "…"
            vicini = {s.get("padre")} | {x["id"] for x in ordinate if x.get("padre") == s["id"]}
            ext = [l for l in s["link"] if l["id"] not in vicini and titoli[l["id"]]["liv"] not in ("VOCE",)]
            link = " ".join(
                f'<span class="ln{"" if l["dich"] else " pr"}">→ {html.escape(titoli[l["id"]]["n"])}</span>'
                for l in ext[:4])
            cls = {"H1": "h1", "INTRO": "h1", "BOX": "box", "NOTA": "box", "VOCE": "voce"}.get(s["liv"], "")
            righe.append(
                f'<li class="{cls}" style="--p:{p}"><b>{html.escape(s["n"])}</b> '
                f'<span class="t">{html.escape(s["titolo"])}</span> <i>p.{html.escape(str(s["p"]))}</i> '
                f'<span class="c">{html.escape(cos)}</span> {link}</li>')
        pagina = (BUILD / "ripasso_modello.html").read_text(encoding="utf-8")
        pagina = pagina.replace("__TITOLO__", html.escape(nome)).replace("__RIGHE__", "\n".join(righe))
        (STUDIO / f"ripasso_cap{cap:02d}.html").write_text(pagina, encoding="utf-8")
    # inventario.md
    TIPI = {"INTRO": "introduzione", "H1": "sezione", "H2": "sottosezione", "H3": "paragrafo", "H4": "sottoparagrafo",
            "BOX": "box con titolo", "NOTA": "box senza titolo", "VOCE": "voce di elenco"}
    md = ["# Inventario dei capitoli 1 e 10", "",
          "Struttura ricavata dai livelli tipografici del PDF (vedi `build/estrai.py`). Le pagine sono quelle del PDF:",
          "ogni capitolo riparte da p. 1. Ogni voce ha la sua scheda in `interrogazione.html`, con lo stesso numero §.", ""]
    for s, p in ordine(schede):
        if s["liv"] == "INTRO":
            md += ["", f"## Capitolo {s['cap']}", ""]
        riga = f"{'  ' * p}- **§ {s['n']}** {s['titolo']} — *{TIPI[s['liv']]}*, p. {s['p']}"
        md.append(riga)
        for e in s.get("elenchi", []):
            md.append(f"{'  ' * (p + 1)}- elenco/tabella: {e['titolo']} (p. {e['p']})")
    (STUDIO / "inventario.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    # cartella pubblicabile (Vercel): solo le pagine, nessun testo estratto dai PDF
    site = STUDIO.parent / "site"
    site.mkdir(exist_ok=True)
    import shutil
    shutil.copy(STUDIO / "interrogazione.html", site / "index.html")
    for c in ("01", "10"):
        shutil.copy(STUDIO / f"ripasso_cap{c}.html", site / f"ripasso_cap{c}.html")
    print(len(ordinate), "schede scritte")


if __name__ == "__main__":
    main()
