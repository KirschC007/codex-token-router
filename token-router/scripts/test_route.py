"""Offline checks for the advisory router. Run: python3 -I -B scripts/test_route.py"""
import runpy
import unittest
from pathlib import Path


router = runpy.run_path(str(Path(__file__).with_name("route.py")))
advise, classify = router["advise"], router["classify"]
catalog = {"models": [
    {"slug": slug, "visibility": "list",
     "supported_reasoning_levels": [{"effort": e} for e in ("low", "medium", "high", "xhigh")]}
    for slug in ("gpt-6-luna", "gpt-6.1-terra", "gpt-6.2-sol", "gpt-6.3-astra")
]}


class Advice(unittest.TestCase):
    def test_examples(self):
        for task, model, effort in [
            ("Wie viel Platz ist frei?", "gpt-6-luna", "low"),
            ("Fasse die Testergebnisse zusammen", "gpt-6-luna", "medium"),
            ("Ändere den Buttontext", "gpt-6.1-terra", "medium"),
            ("Fülle das Formular im Browser aus", "gpt-6.1-terra", "medium"),
            ("Bediene die Mac-App", "gpt-6.1-terra", "medium"),
            ("Prüfe in Safari alle Buttons und erstelle Screenshots", "gpt-6.1-terra", "high"),
            ("Manuelle Browserabnahme", "gpt-6.1-terra", "high"),
            ("Programmiere einen Playwright-Test für den Browser", "gpt-6.2-sol", "medium"),
            ("Behebe den Fehler aus dem Browsertest", "gpt-6.2-sol", "high"),
            ("Entwickle eine neue API über drei Services", "gpt-6.3-astra", "high"),
            ("Programmiere eine anspruchsvolle Optimierung", "gpt-6.3-astra", "medium"),
            ("Schreibe eine vollständige Wetter-App", "gpt-6.3-astra", "high"),
            ("Analysiere den bestehenden Code", "gpt-6.2-sol", "high"),
            ("Implementiere die Datenstruktur", "gpt-6.2-sol", "high"),
            ("Prüfe die Sicherheit der Anmeldung", "gpt-6.3-astra", "xhigh"),
            ("Untersuche den Bug über mehrere Dienste", "gpt-6.3-astra", "high"),
            ("Formatiere diese Liste", "gpt-6-luna", "medium"),
            ("Formatiere die externe SSD", "gpt-6.3-astra", "xhigh"),
            ("Mach wieder Platz", "gpt-6.3-astra", "xhigh"),
            ("Verschiebe 20 GB auf die externe SSD", "gpt-6.3-astra", "xhigh"),
            ("Lies den Status der Datenbankmigration aus", "gpt-6-luna", "low"),
        ]:
            with self.subTest(task=task):
                advice = advise(classify(task), catalog, model, effort)
                self.assertEqual(advice["status"], "match")
                self.assertIsNone(advice["hint"])

    def test_comparison(self):
        for current, effort, speed in [
            ("gpt-6-luna", "medium", None),
            ("gpt-6.1-terra", "low", None),
            ("gpt-6.1-terra", "medium", "fast"),
        ]:
            result = advise("visual", catalog, current, effort, speed, minutes=10, lower_usage=True)
            self.assertEqual(result["status"], "mismatch")
            self.assertEqual(result["action"], "pause")
            hint = result["hint"]
            self.assertIn("10 Minuten", hint)
            self.assertIn("„go“", hint)
            self.assertIn("„trotzdem“", hint)
            self.assertIn("Aktuell:", hint)
            if speed == "fast":
                self.assertIn("Tempoempfehlung: Standard", hint)
                self.assertNotIn("Modellempfehlung", hint)
            else:
                self.assertIn("Modellempfehlung: GPT-6.1 Terra Medium", hint)
                self.assertIn(result["reason"], hint)
            self.assertEqual(result["model"], "gpt-6.1-terra")

    def test_threshold(self):
        for minutes, high, pause in [
            (None, False, False), (0, False, False), (9, False, False),
            (10, False, True), (30, False, True), (4, True, True),
            (None, True, True), (30, True, True),
        ]:
            with self.subTest(minutes=minutes, high=high):
                result = advise("qa", catalog, "gpt-6-luna", "high",
                                minutes=minutes, high_tokens=high)
                self.assertEqual(result["action"], "pause" if pause else "continue")
                self.assertEqual(bool(result["hint"]), pause)
                if high:
                    self.assertIn("Tokenverbrauch", result["hint"])
                if pause:
                    self.assertIn("GPT-6 Luna High", result["hint"])
                    self.assertIn("GPT-6.1 Terra High", result["hint"].splitlines()[0])

    def test_no_pause_when_matching_uncertain_or_resuming(self):
        for current, effort, resume in [
            ("gpt-6.1-terra", "high", False), (None, None, False),
            ("auto", None, False), ("gpt-6.1-terra", None, False),
            ("gpt-6-luna", "high", True),
        ]:
            result = advise("qa", catalog, current, effort, minutes=30,
                            high_tokens=True, continuation=resume)
            self.assertEqual(result["action"], "continue")
            self.assertIsNone(result["hint"])
        for word in ("go", "trotzdem", "weiter", "mehr"):
            self.assertIsNone(classify(word))

    def test_no_guessing(self):
        for result in [
            advise("qa", catalog),
            advise("qa", catalog, "auto"),
            advise("qa", catalog, "gpt-6.1-terra"),
            advise("deep", {"models": catalog["models"][:-1]}, "gpt-6-luna", minutes=30),
            advise(classify("weiter"), catalog, "gpt-6.3-astra"),
            advise(classify("go"), catalog, "gpt-6.1-terra"),
        ]:
            self.assertIn(result["status"], {"unknown", "needs_context", "unavailable"})
            self.assertIsNone(result["hint"])


    def test_quality_floor(self):
        for tier, model, effort in [
            ("normal", "gpt-6.3-astra", "high"),
            ("debug", "gpt-6.3-astra", "medium"),
            ("complex", "gpt-6.3-astra", "xhigh"),
            ("deep", "gpt-6.3-astra", "xhigh"),
            ("critical", "gpt-6.3-astra", "max"),
            ("qa", "gpt-6.3-astra", "high"),
        ]:
            for evidence in (False, True):
                with self.subTest(tier=tier, evidence=evidence):
                    result = advise(tier, catalog, model, effort, minutes=30,
                                    equal_quality=evidence, lower_usage=evidence)
                    self.assertEqual(result["status"], "keep")
                    self.assertEqual(result["model"], model)
                    self.assertEqual(result["thinking"], effort)
                    self.assertIsNone(result["hint"])

    def test_cost_requires_both_signals(self):
        for quality in (False, True):
            for saving in (False, True):
                result = advise("routine", catalog, "gpt-6.3-astra", "high",
                                equal_quality=quality, lower_usage=saving, minutes=15)
                self.assertEqual(result["action"] == "pause", quality and saving)
        self.assertIsNone(advise("qa", catalog, "gpt-6.1-terra", "high",
                                 "fast", minutes=30)["hint"])

    def test_programming_levels(self):
        for tier, expected in [("advanced", "medium"), ("complex", "high"),
                               ("deep", "high"), ("critical", "xhigh")]:
            result = advise(tier, catalog, "gpt-6.2-sol", "high", high_tokens=True)
            self.assertEqual(result["model"], "gpt-6.3-astra")
            self.assertEqual(result["thinking"], expected)
            self.assertEqual(result["action"], "pause")
            self.assertNotIn("Xhigh", result["hint"])

    def test_guardrails(self):
        self.assertIsNone(classify("Schreibe mir eine App die das Wetter analysiert, erst besprechen"))
        self.assertIsNone(classify("Bau eine Wetter-App"))
        self.assertIsNone(classify("Schreibe mir eine App die das Wetter analysiert"))
        for model, level, explicit in [("other", "high", False), ("gpt-6-luna", None, False),
                                       ("gpt-6-luna", "high", True)]:
            self.assertIsNone(advise("deep", catalog, model, level, minutes=30,
                                     explicit=explicit)["hint"])
        self.assertIsNone(advise("critical", {"models": []}, "gpt-6-luna", "high",
                                 high_tokens=True)["hint"])


if __name__ == "__main__":
    unittest.main()
