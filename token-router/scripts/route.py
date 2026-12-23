"""Lokale Modellberatung – keine Sitzungsstarts und keine Änderungen."""
import argparse
from contextlib import closing
import json
import os
from pathlib import Path
import re
import sqlite3
import sys
from uuid import UUID

LUNA, TERRA = "gpt-6-luna", "gpt-6.1-terra"
SOL, ASTRA = "gpt-6.2-sol", "gpt-6.3-astra"
VERSION = "2.0.0"
NAMES = {LUNA: "GPT-6 Luna", TERRA: "GPT-6.1 Terra", SOL: "GPT-6.2 Sol", ASTRA: "GPT-6.3 Astra"}
TIERS = {
    "status": (LUNA, "low", "eindeutige Statusabfrage"),
    "routine": (LUNA, "medium", "begrenzte Routine oder Zusammenfassung"),
    "simple": (TERRA, "medium", "kleine, isoliert prüfbare Codeänderung"),
    "visual": (TERRA, "medium", "Browser- oder Desktop-Bedienung"),
    "qa": (TERRA, "high", "manuelle Abnahme oder komplexer Bedienablauf"),
    "feature": (SOL, "medium", "klar begrenztes Feature oder Testskript"),
    "analysis": (SOL, "high", "bestehenden Code nachvollziehen und erklären"),
    "normal": (SOL, "high", "reguläre Entwicklung mit Tests"),
    "debug": (SOL, "high", "lokal begrenzte Fehlerbehebung"),
    "advanced": (ASTRA, "medium", "anspruchsvolle, eingegrenzte Programmierung"),
    "complex": (ASTRA, "high", "vollständige App oder komponentenübergreifendes Feature"),
    "deep": (ASTRA, "high", "Architektur oder schwierige Systemdiagnose"),
    "critical": (ASTRA, "xhigh", "kritische Migration, Sicherheit oder Datenverlustrisiko"),
}

# A conservative guard, not a universal model ranking. Never suggest changing
# to a smaller family by default. For repository Q&A, Sol High can be a good fit.
FAMILIES = (LUNA, TERRA, SOL, ASTRA)
BOUNDED = {"status", "routine", "simple", "visual", "feature"}


def classify(task):
    """Nur für kurze CLI-Beispiele. Im Chat hat die Einordnung im Kontext Vorrang."""
    text = " ".join(task.casefold().split()).strip(" .!?")
    if not text or text in {"go", "trotzdem", "ja", "mehr", "weiter", "mach", "mach es", "resume", "weiter so", "mach weiter"}:
        return None

    def has(pattern):
        return re.search(pattern, text) is not None

    if has(r"^(?:lies|zeige?|prüfe) (?:nur )?(?:den )?status (?:der |von )?[\w-]+(?: aus)?$"):
        return "status"
    if has(r"erst (?:mal )?besprechen|noch nicht (?:bauen|umsetzen)|nur (?:eine )?idee"):
        return None
    if has(r"security|sicherheit|authent|autoris|oauth|zahlung|payment|datenverlust|"
           r"lösch|loesch|delete|auslager|verschieb|bereinig|mach.*platz|"
           r"(?:format|reset).*(?:ssd|festplatte|volume|datenträger|laufwerk|disk)") or (
            has(r"migra|umzug|rollback") and has(r"kritisch|produktion|\bprod\b|live|datenbank|database")):
        return "critical"
    if has(r"architektur|architect|migration|produktion|\bprod\b|deploy|rollback|release.freigabe|"
           r"datenbank|database|race condition|systemübergreifend"):
        return "deep"
    cross = has(r"cross.service|(?:mehrer\w*|zwei|drei|\d+) (?:dienste|services|repos|komponenten)")
    fix = has(r"debug|beheb|fix|ursache|root cause|reparier|korrigier.*fehler")
    if cross:
        return "deep" if fix or has(r"fehler|bug") else "complex"
    if has(r"(?:komplex|schwierig|knifflig)") and (fix or has(r"fehler|bug")):
        return "deep"
    if has(r"(?:komplex\w*|vollständig\w*|komplett\w*|fertig\w*) .*?(?:feature|app\b|website|plattform)"):
        return "complex"
    if has(r"anspruchsvoll|algorithmus|optimier.*laufzeit|nebenläufig"):
        return "advanced"
    if has(r"^(?:erklär|analysier|versteh|wie funktioniert).*?(?:code|repo|funktion|klasse)") and not fix:
        return "analysis"
    if has(r"^(?:bau|schreib|programmier|entwick|erstell)\w* (?:mir |uns )?(?:eine? |die )?"
           r"(?:neue? )?(?:[\w-]*app\b|website\b|plattform\b)"):
        return None  # scope unclear: a prototype or the entire product?
    if has(r"^(?:fasse|fass|summarize).*?(?:ergebnis|tests?|bericht|report)") and not has(r"\bund\b"):
        return "routine"
    if fix:
        return "debug"
    if has(r"playwright|selenium|testskript|testcode") and has(r"schreib|bau|programmi|implement|erstell|generier"):
        return "feature"
    if has(r"abnahme|manuell.*(?:test|prüf)|(?:test|prüf).*manuell|screenshot|visual.*test|"
           r"nutzerfluss|benutzerablauf|end.to.end|mehrstufig|rollenwechsel"):
        return "qa"
    if has(r"browser|chrome|safari|firefox|desktop|computer use|mac.app|klick|formular.*füll|füll.*formular|"
           r"(?:öffne|bedien|navigier).*?(?:app|finder|webseite|website|menü)"):
        return "visual"
    if has(r"^(?:wie viel .*frei|status\b|zeige? |liste |list |show )") and not has(r"\bund\b|;"):
        return "status"
    if has(r"^(?:sortier|übersetz|formatier|fass|korrigiere tippfehler)") and not has(r"\bund\b|;"):
        return "routine"
    if has(r"^(?:ändere|ersetze).*?(?:buttontext|beschriftung|konstante)") and not has(r"\bund\b"):
        return "simple"
    if has(r"feature|abgegrenzt|isoliert.*(?:test|modul)"):
        return "feature"
    return "normal"


def thread_selection(root, thread_id):
    """Only this thread's recorded selection. Never infer it from global defaults."""
    if not thread_id:
        return None, None
    try:
        key = str(UUID(thread_id))
        uri = (root / "state_5.sqlite").absolute().as_uri() + "?mode=ro"
        with closing(sqlite3.connect(uri, uri=True, timeout=0.15)) as db:
            row = db.execute("SELECT model, reasoning_effort FROM threads WHERE id = ?", (key,)).fetchone()
        if row and isinstance(row[0], str) and re.fullmatch(r"[a-z0-9._-]+", row[0]):
            return row[0], row[1] if row[1] in EFFORTS else None
    except (ValueError, OSError, sqlite3.Error):
        pass
    return None, None


EFFORTS = ("low", "medium", "high", "xhigh", "max", "ultra", "persistent")


def advise(tier, catalog, current=None, effort=None, speed=None, *,
           minutes=None, high_tokens=False, continuation=False,
           equal_quality=False, lower_usage=False, explicit=False):
    silent = {"action": "continue", "hint": None}
    if continuation:
        return dict(silent, status="continuation")
    if explicit:
        return dict(silent, status="explicit")
    if not tier:
        return dict(silent, status="needs_context")
    model, level, reason = TIERS[tier]
    supported = any(
        item.get("visibility") == "list" and item.get("slug") == model
        and any(e.get("effort") == level for e in item.get("supported_reasoning_levels", []))
        for item in catalog["models"]
    )
    if not supported:
        return dict(silent, tier=tier, status="unavailable")
    result = {"tier": tier, "model": model, "thinking": level, "speed": "standard",
              "reason": reason, **silent}
    if current not in FAMILIES or effort not in EFFORTS:
        return dict(result, status="unknown")

    # The target is a quality threshold. A different setting is not itself
    # a reason to interrupt. Cost evidence must refer to the current plan.
    same = current == model and effort == level
    higher_family = FAMILIES.index(current) > FAMILIES.index(model)
    higher_effort = EFFORTS.index(effort) > EFFORTS.index(level)
    downshift = higher_family or (current == model and higher_effort)
    if downshift and not (tier in BOUNDED and equal_quality and lower_usage):
        return dict(result, status="keep", model=current, thinking=effort,
                    speed=speed, reason="kein gesicherter Vorteil einer Herabstufung")
    if same:
        if speed not in ("fast", "ultrafast") or not lower_usage:
            return dict(result, status="match", speed=speed)
    if not high_tokens and (minutes is None or minutes < 10):
        return dict(result, status="mismatch")

    def label(slug, value):
        name = "Extra High" if value == "xhigh" else value.title()
        return f"{NAMES[slug]} {name}"

    actual = label(current, effort)
    if speed:
        actual += " · " + speed.title()
    if same:
        hint = "💡 **Tempoempfehlung: Standard** – geringerer Verbrauch bei gleichem Modell."
    else:
        why = reason
        if downshift:
            why += "; vergleichbare Qualität bei geringerem erwartetem Verbrauch"
        hint = f"💡 **Modellempfehlung: {label(model, level)}** · Standard – {why}."
    estimate = [f"ca. {minutes} Minuten"] if minutes is not None else []
    if high_tokens:
        estimate.append("hoher Tokenverbrauch erwartet")
    hint += f"\n\nAktuell: {actual}. Aufwand: {', '.join(estimate)}."
    hint += "\n\nBitte manuell wechseln und „go“ schreiben oder mit „trotzdem“ unverändert starten."
    return dict(result, status="mismatch", action="pause", hint=hint)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--version", action="version", version=VERSION)
    parser.add_argument("--equal-quality", action="store_true", help="Qualität für diese Aufgabe nachweislich vergleichbar")
    parser.add_argument("--lower-usage", action="store_true", help="Konkreter Verbrauchsvorteil im aktuellen Tarif belegt")
    parser.add_argument("--explicit", action="store_true", help="Auswahl oder direkter Start ausdrücklich vorgegeben")
    parser.add_argument("--clarify", action="store_true", help="Umfang erst klären, keine Wechselaufforderung")
    parser.add_argument("--tier", choices=TIERS, help="Ohne Stufe: kurzes Beispiel über stdin")
    parser.add_argument("--current-model", help="Aktuelle Modell-ID statt lokaler Thread-Metadaten")
    parser.add_argument("--current-effort", choices=EFFORTS)
    parser.add_argument("--current-speed", choices=("standard", "fast", "ultrafast"))
    parser.add_argument("--minutes", type=int, help="Geschätzte Gesamtdauer in Minuten")
    parser.add_argument("--high-tokens", action="store_true", help="Hoher Tokenbedarf erwartet")
    parser.add_argument("--continuation", action="store_true", help="Bereits geprüfte Aufgabe fortsetzen")
    args = parser.parse_args()
    if args.minutes is not None and args.minutes < 0:
        parser.error("--minutes darf nicht negativ sein")
    if args.current_effort and not args.current_model:
        parser.error("--current-effort benötigt --current-model")
    tier = args.tier
    if args.continuation or args.explicit or args.clarify:
        tier = None
    elif not tier:
        if sys.stdin.isatty():
            print("Kurzes Beispiel ohne vertrauliche Daten: ", end="", file=sys.stderr, flush=True)
        text = sys.stdin.readline(32001) if sys.stdin.isatty() else sys.stdin.read(32001)
        if not text.strip() or len(text) > 32000 or "\x00" in text:
            parser.error("Bitte eine konkrete Aufgabe oder --tier angeben.")
        tier = classify(text)
    root = Path(os.getenv("CODEX_HOME") or Path.home() / ".codex")
    current, effort = args.current_model, args.current_effort
    if tier and not current:
        current, effort = thread_selection(root, os.getenv("CODEX_THREAD_ID"))
    try:
        catalog = json.loads((root / "models_cache.json").read_bytes()) if tier else {}
        result = advise(tier, catalog, current, effort, args.current_speed,
                        minutes=args.minutes, high_tokens=args.high_tokens,
                        continuation=args.continuation, explicit=args.explicit,
                        equal_quality=args.equal_quality, lower_usage=args.lower_usage)
    except (OSError, KeyError, TypeError, AttributeError, ValueError):
        result = {"status": "catalog_unknown", "action": "continue", "hint": None}
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
