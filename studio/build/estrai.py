"""Estrae testo pagina per pagina (UTF-8), struttura dei titoli e immagini di controllo dai due PDF.

Uso: python -I estrai.py
Output in studio/build/fonte/:
  capXX_pNN.txt     testo della pagina, senza apici delle note
  capXX_titoli.json titoli rilevati dai livelli tipografici
  capXX_pNN.png     render delle pagine (per controllare figure e tabelle)
"""
import fitz, json, re, sys, pathlib

BASE = pathlib.Path(__file__).resolve().parents[2]
OUT = pathlib.Path(__file__).resolve().parent / "fonte"
OUT.mkdir(exist_ok=True)

PDF = {
    "01": next(BASE.glob("004_*.pdf")),
    "10": next(BASE.glob("013_*.pdf")),
}


def livello(span, testo):
    f, s = span["font"], round(span["size"], 1)
    if "Verdana" not in f:
        return None
    if s == 14.3 and "Bold" in f:
        return "H1"
    if s == 12.1 and "Bold" in f:
        return "H2"
    if s == 11.0 and "Bold" in f:
        return "BOX" if testo.upper() == testo and any(c.isalpha() for c in testo) else "H3"
    if s == 11.0 and "Italic" in f:
        return "H4"
    if s == 10.9 and "Bold" in f:
        return "NOTA"  # NOTE / WARNING
    return None


def main():
    render = "--png" in sys.argv
    for cap, path in PDF.items():
        d = fitz.open(path)
        titoli = []
        for n, p in enumerate(d, 1):
            righe = []
            for b in p.get_text("dict")["blocks"]:
                for l in b.get("lines", []):
                    parti = []
                    for s in l["spans"]:
                        t = s["text"]
                        # apice (flag 1) = rimando a nota: lo scarto
                        if s["flags"] & 1 and re.fullmatch(r"\s*\d+\s*", t):
                            continue
                        parti.append(t)
                    testo = "".join(parti)
                    righe.append(testo)
                    s0 = l["spans"][0]
                    lv = livello(s0, testo.strip())
                    # termine di un elenco di approfondimento: riga tutta in Times corsivo 11, allineata a sinistra
                    piene = [s for s in l["spans"] if s["text"].strip()]
                    tt = testo.strip()
                    if (not lv and piene and l["bbox"][0] < 15 and len(tt) < 90
                            and all("Times" in s["font"] and "Italic" in s["font"] and round(s["size"], 1) == 11.0 for s in piene)
                            and not tt.startswith(("Table", "Figure")) and not tt.endswith(".")):
                        lv = "VOCE"
                    if lv and testo.strip():
                        # unisce titoli spezzati su più righe consecutive
                        if titoli and titoli[-1]["pagina"] == n and titoli[-1]["livello"] == lv and titoli[-1].get("_cont"):
                            titoli[-1]["titolo"] += " " + testo.strip()
                        else:
                            titoli.append({"pagina": n, "livello": lv, "titolo": testo.strip(), "_cont": True})
                    elif titoli:
                        titoli[-1]["_cont"] = False
                righe.append("")
            txt = "\n".join(righe)
            assert "�" not in txt, f"carattere sostitutivo in cap{cap} p{n}"
            (OUT / f"cap{cap}_p{n:02d}.txt").write_text(txt, encoding="utf-8")
            if render:
                p.get_pixmap(dpi=80).save(OUT / f"cap{cap}_p{n:02d}.png")
        for t in titoli:
            t.pop("_cont", None)
        (OUT / f"cap{cap}_titoli.json").write_text(json.dumps(titoli, ensure_ascii=False, indent=1), encoding="utf-8")
        print(cap, d.page_count, "pagine,", len(titoli), "titoli")


if __name__ == "__main__":
    main()
