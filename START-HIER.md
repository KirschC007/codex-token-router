# Token-Router 2.0 für Codex

Dieser deutschsprachige Skill berät bei der Modellwahl. Qualität geht vor Verbrauch.
Er stellt nichts um, benötigt keinen API-Schlüssel und ist kein eigenständiges Programm.
Für den lokalen Vergleich brauchst du Codex mit Skills und Python 3.9 oder neuer (nur Standardbibliothek).

## Installation

1. ZIP entpacken. Den ganzen Ordner **token-router** nach `~/.agents/skills/` kopieren. Der Zielpfad ist `~/.agents/skills/token-router/SKILL.md`. Unter Windows steht `~` für deinen Benutzerordner. Auf dem Mac öffnet ⌘⇧G im Finder den eingegebenen Pfad. Fehlende Ordner anlegen.
2. Falls der Skill schon installiert ist: zuerst die alte Version außerhalb der Skill-Ordner sichern. Nur eine Version aktiv lassen. Keine fremden Regeln oder Einstellungen überschreiben.
3. In einem neuen Codex-Chat testen: „Nutze $token-router. Welche Stufe würdest du für eine vollständige App mit mehreren Komponenten empfehlen? Nur beraten.“ Erwartung: Astra 6.3 High als Ziel, sofern verfügbar. Falls der Skill nicht erscheint, Codex neu öffnen.

## Für regelmäßige Vorabprüfungen

Den folgenden Block einmal in die **eigene** `~/.codex/AGENTS.md` einfügen (bei abweichendem Codex-Verzeichnis dort). Bestehende Regeln erhalten. Für nur ein Projekt stattdessen dessen lokale AGENTS.md verwenden. Ohne Block ist der Skill auch direkt per `$token-router` aufrufbar.

```markdown
## Token-Router 2.0
Bei neuen oder wesentlich geänderten Aufgaben erst den Umfang klären, wenn er die
Modellwahl beeinflusst. Ab geschätzten 10 Minuten oder hohem Tokenbedarf einmal
vor der Umsetzung $token-router anwenden. Qualität vor Verbrauch. Nur bei
begründetem Wechsel und action=pause den hint als eigene Antwort zeigen und
abwarten. Nach manuellem Wechsel mit „go“ oder unverändert mit „trotzdem“
fortfahren. Keine erneute Empfehlung für reine Fortsetzungen. Kurze Aufgaben
ohne hohen Tokenbedarf direkt erledigen. Bewusste Nutzerauswahl respektieren.
Nie selbst umstellen, Chats starten oder Freigaben und Tests überspringen.
```

Der Block ist eine Arbeitsanweisung für Codex, kein garantierter technischer Hook.
Die Aufwandsschätzung und die einmalige Erinnerung erfolgen im Gesprächskontext.
Bei mehreren Projekten können projektspezifische Regeln gelten.

## Funktionsprüfung ohne Modellaufruf

Im entpackten Ordner `token-router` im Terminal ausführen (unter Windows ggf. `py -3` statt `python3`):

```sh
python3 -I -B scripts/test_route.py -v
python3 -I -B scripts/route.py --tier advanced --minutes 20 --current-model gpt-6.2-sol --current-effort high
```

Die Tests laufen mit einem synthetischen Modellkatalog. Der zweite Befehl simuliert nur die aktuelle Auswahl. Er liefert bei lokal verfügbarem Astra 6.3 Medium eine Empfehlung mit `action=pause`. Das Skript gibt JSON zurück, Codex übernimmt die Unterhaltung. Bei `continue` gibt es keine Wechselaufforderung. Die vollständige Zuordnung steht in `token-router/SKILL.md`.

## Datenschutz und Grenzen

Das Vergleichsskript arbeitet lokal, ohne Netzwerk, Telemetrie oder eigene Protokolle. Es prüft `models_cache.json` im Codex-Verzeichnis. Ohne vorgegebene Auswahl liest es aus `state_5.sqlite` bei bekannter Thread-ID nur Modell und Denkstufe des aktuellen Threads, keine Nachrichten. Diese internen Formate können sich ändern. Ist der Katalog, das Modell oder die aktuelle Auswahl unbekannt, bleibt die automatische Empfehlung aus. Es gibt keine Garantie für Qualität oder Abo-Ersparnis. Für die Nutzung von Codex selbst gelten die jeweiligen Konto- und Datenschutzbedingungen.

**Deinstallation:** Nur den installierten Skill-Ordner aus dem Suchpfad verschieben und den oben eingefügten Block entfernen.

[Codex-Skills](https://learn.chatgpt.com/docs/build-skills) · [Globale Anweisungen](https://learn.chatgpt.com/docs/agent-configuration/agents-md) · [Modellwahl](https://learn.chatgpt.com/docs/model-selection)
