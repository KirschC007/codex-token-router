---
name: token-router
description: Qualitätsorientierte Modellberatung für Codex. Vor neuen oder wesentlich geänderten Aufgaben ab geschätzten 10 Minuten oder bei hohem Tokenbedarf die Wahl prüfen. Erst Umfang klären, nur bei begründetem Wechsel vor dem Start fragen. Nie selbst umstellen.
---

# Token-Router 2.0

Ergebnisqualität zuerst, Abo-Verbrauch nur bei vergleichbarer Qualität. Nur beraten: kein Umschalten, kein neuer Chat, keine Agenten, keine Änderung an Einstellungen oder laufenden Prozessen, keine Zusatzkäufe. Freigaben, Tests, Sicherheitsprüfungen und vereinbarte manuelle Abnahmen bleiben erhalten.

## Vor der Umsetzung

1. **Gespräch einordnen.** Nur neue oder wesentlich geänderte Aufgaben prüfen. Bei Beratung die Frage beantworten, ohne Startaufforderung. Wenn z. B. „Wetter-App bauen“ Prototyp oder vollständiges Produkt bedeuten kann, erst die entscheidende Anforderung klären. Nach Klärung vor der Umsetzung einmal prüfen, auch wenn sie mit „go“ beginnt. Keine unnötigen Fragen bei klarem Ziel.
2. **Aufwand schätzen.** Kurze Arbeiten ohne hohen Tokenbedarf direkt erledigen. Ab geschätzt 10 Minuten **oder** hohem Tokenbedarf (z. B. viele Screenshots, lange Dokumente oder zahlreiche Prüfungen) die anspruchsvollste tatsächlich benötigte Phase wählen. Risiko und Fehlerfolgen überstimmen Routine. Bei begründetem Zweifel zwischen Sol und Astra für anspruchsvolle Programmierung Astra wählen. Nicht nach Promptlänge entscheiden.
3. **Lokal vergleichen.** Relativ zum Skill z. B. `python3 -I -B scripts/route.py --tier advanced --minutes 20`, mit eigener Schätzung und/oder `--high-tokens`. Keine Rohprompts, Logs oder Kundendaten übergeben. Das Skript liest nur Modellkatalog und ggf. Modell/Denkstufe des aktuellen Threads. Eine verlässlich bekannte Ist-Auswahl hat Vorrang: z. B. `--current-model gpt-6.2-sol --current-effort high`. Tempo nur bei Gewissheit per `--current-speed fast` etc. angeben. Keine globalen Defaults als Beleg. Bei fehlendem Python, widersprüchlichen oder unsicheren Angaben kein Wechselhinweis.
4. **Entscheidung.** Nur bei belegter Abweichung und `action=pause` den `hint` als eigene sichtbare Antwort ausgeben, vor der Arbeit auf Entscheidung warten. Keine nachträgliche Empfehlung. Bei „go“ nach manuellem Wechsel oder „trotzdem“ mit bestehender Auswahl im selben Chat fortfahren. Gleichwertige Antworten akzeptieren. Eine Rückfrage ist keine Freigabe. Bei expliziter Wahl oder Wunsch nach direktem Start nicht unterbrechen.
5. **Einmalig.** Reine Fortsetzungen nicht erneut prüfen. Keine Wiederholung, auch nicht nach „weiter“ oder „mehr“. Bei fachlichen Fehlschlägen spätestens nach drei gleichartigen Versuchen ohne neue Evidenz Strategie prüfen; bei Risiko früher. Eingaben, Berechtigungen und Umgebungsfehler von Modellgrenzen unterscheiden. Nur bei wesentlich neuer Aufgabe neu routen.

## Ziele bei Standardtempo

| Stufe | Aufgabe | Ziel |
|---|---|---|
| status / routine | Eindeutige Statusabfrage / begrenzte Routine, Zusammenfassung | Luna Low / Medium |
| simple / visual | Isolierte kleine Änderung / Browser oder Desktop bedienen | Terra Medium |
| qa | Manuelle Abnahme, komplexe Benutzerwege | Terra High |
| feature | Klar abgegrenztes Feature, Testskript, Text | Sol Medium |
| analysis / normal / debug | Code verstehen / regulär programmieren / lokalen Fehler beheben | Sol High |
| advanced | Anspruchsvolle, eingegrenzte Programmierung | Astra 6.3 Medium |
| complex / deep | Vollständige App, komplexe Features / Architektur, schwierige Fehlerdiagnose | Astra 6.3 High |
| critical | Kritische Migrationen, Sicherheitsprüfung, Datenverlustrisiko | Astra 6.3 Extra High |

Bei einer ausdrücklich erbetenen Empfehlung die Zielstufe und ihre Begründung nennen. Diese Heuristik ist kein Leistungsnachweis. Max nur auf gesonderte Rückfrage bei außergewöhnlichen ungelösten Problemen besprechen. Keine automatische Empfehlung von Max, Ultra, Persistent, Fast oder GPT-6.2 Astra.

## Sparen ohne Qualitätsverlust

Eine höhere Einstellung allein ist kein Wechselgrund. `--equal-quality` nur bei vergleichbarer Qualität anhand gleicher Abnahmekriterien, `--lower-usage` nur bei belegbarem, relevantem Vorteil im aktuellen Tarif setzen. Keine Ableitung allein aus Tokenzahl oder API-Preisen. Nur bei beiden Nachweisen und klar begrenzten Aufgaben kommt eine Herabstufung in Betracht. Ein reiner Tempohinweis braucht den Verbrauchsnachweis. Ohne Beleg aktuelle geeignete Einstellung behalten.

Relevante Ausschnitte lesen, gültige Ergebnisse wiederverwenden, redundante Prüfungen und unnötige Parallelität vermeiden. Fehlende Prüfungen offen nennen. Bei Abo-Fragen verfügbare Restquote und Reset nur lesend prüfen. Keine garantierte Ersparnis versprechen.
