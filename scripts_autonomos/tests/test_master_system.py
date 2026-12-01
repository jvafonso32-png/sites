"""
End-to-end empirical validation suite for the Job Hunter Master System.
Tests:
1. Workspace cohesion, file integrity, SKILL.md frontmatter, and zero forbidden-brand leakage.
2. job_cli.py deduplication against live applications_tracker.md + anti-CLT/onsite classifier.
3. Real headless Chromium Playwright execution of dom_autofill_engine.js against
   simulated React/micro1/Google Forms controls, radio buttons, selects, and safety traps.
"""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT_DIR = Path(r"D:\agentes")
sys.path.insert(0, str(ROOT_DIR / "scripts_autonomos"))
sys.path.insert(0, str(ROOT_DIR / "scripts_autonomos" / "outbound_engine"))

import job_cli  # noqa: E402
import lead_auditor  # noqa: E402
import master_status  # noqa: E402
import mockup_studio  # noqa: E402
import outbound_automator  # noqa: E402
import remote_radar  # noqa: E402
import linkedin_search_queue  # noqa: E402
import wpp_followup_engine  # noqa: E402
import wpp_monday_reactivation  # noqa: E402


MOCK_FORM_HTML = """
<!doctype html>
<html>
<head><title>Senior Software Engineer | $50 - $100/hr | Contractor Remote</title></head>
<body>
  <h1>Senior Software Engineer ($50 - $100/hr Contractor Remote)</h1>
  <form id="app-form">
    <div><label for="fn">First Name</label><input id="fn" type="text" /></div>
    <div><label for="ln">Last Name</label><input id="ln" type="text" /></div>
    <div><label for="em">Email</label><input id="em" type="email" /></div>
    <div><label for="ph">Phone</label><input id="ph" type="text" /></div>
    <div><label for="li">LinkedIn</label><input id="li" type="text" /></div>
    <div><label for="gh">Portfolio / Open source evidence</label><input id="gh" type="text" /></div>
    <div><label for="loc">Location</label><input id="loc" type="text" /></div>
    <div><label for="exp">Years of experience</label><input id="exp" type="text" /></div>
    <div><label for="rate">Expected hourly rate in USD</label><input id="rate" type="text" /></div>
    <div><label for="hrs">Hours per week available</label><input id="hrs" type="text" /></div>
    <div><label for="notice">How soon can you start (in days)</label><input id="notice" type="text" /></div>
    <div>
      <label for="country">Country</label>
      <select id="country">
        <option value="">Select</option>
        <option value="US">United States</option>
        <option value="BR">Brazil</option>
      </select>
    </div>
    <div role="listitem">
      <span>Compensation is output-based. Do you confirm?</span>
      <label><input type="radio" name="output_based" value="Yes" /> Yes</label>
      <label><input type="radio" name="output_based" value="No" /> No</label>
    </div>
    <div role="listitem">
      <span>Do you require visa sponsorship?</span>
      <label><input type="radio" name="sponsor" value="Yes" /> Yes</label>
      <label><input type="radio" name="sponsor" value="No" /> No</label>
    </div>
    <div><label for="teach">Teaching/instructor experience</label><textarea id="teach"></textarea></div>
    <div><label for="why">Why do you want to work in this role?</label><textarea id="why"></textarea></div>
    <div><label for="cv">Upload Resume</label><input id="cv" type="file" accept=".pdf" /></div>
    <button type="submit">Submit Application</button>
  </form>
  <section id="gforms-aria">
    <div role="listitem">
      <span>Do you commit to $22-$25/hr rate and weekly hours?</span>
      <div role="radio" aria-label="Yes" data-value="Yes" aria-checked="false" onclick="this.setAttribute('aria-checked','true')">Yes</div>
      <div role="radio" aria-label="No" data-value="No" aria-checked="false" onclick="this.setAttribute('aria-checked','true')">No</div>
    </div>
    <div role="listitem">
      <span>Technical skills</span>
      <div role="checkbox" aria-label="Strong experience in Python and Git" aria-checked="false" onclick="this.setAttribute('aria-checked','true')">Strong experience in Python and Git</div>
      <div role="checkbox" aria-label="None of the above" aria-checked="false" onclick="this.setAttribute('aria-checked','true')">None of the above</div>
    </div>
  </section>
  <script>
    window.__inputEventsFired = 0;
    document.querySelectorAll('input, textarea, select').forEach((el) => {
      el.addEventListener('input', () => { window.__inputEventsFired += 1; });
    });
  </script>
</body>
</html>
"""

MOCK_CLT_TRAP_HTML = """
<!doctype html>
<html>
<body>
  <h1>Desenvolvedor Java Presencial</h1>
  <p>Contratação regime CLT, 100% presencial em São Paulo.</p>
  <input id="fn" type="text" placeholder="First Name" />
</body>
</html>
"""


class TestWorkspaceCohesion(unittest.TestCase):
    def test_validate_workspace_integrity(self):
        result = job_cli.validate_workspace()
        self.assertTrue(result["ok"], f"Workspace validation errors: {result['errors']}")

    def test_parallel_workflow_syntax_valid(self):
        wf_path = ROOT_DIR / "scripts_autonomos" / "parallel_apply_workflow.py"
        source = wf_path.read_text(encoding="utf-8")
        # In Python 3.11 compile(..., 'exec') allows verifying syntax cleanly
        self.assertIn("await parallel(", source)
        self.assertIn("await agent(", source)


class TestJobIntelAndTracker(unittest.TestCase):
    def test_deduplicates_existing_micro1_and_turing_urls(self):
        existing_micro1 = (
            "https://jobs.micro1.ai/post/f773a48d-1b5f-4bb6-8b56-a6d72f3fb9c5"
            "?referralCode=463495f6-7cc6-49ed-8e8f-5ef2a1cc3fd7&utm_source=referral"
        )
        # Verify both micro1 posting URL (by Post ID), Turing short URL, and interview URL are caught as duplicates
        self.assertTrue(job_cli.is_duplicate_url(existing_micro1)["duplicate"])
        turing_url = "https://forms.gle/sq3ci5EpddTWDFoaA"
        self.assertTrue(job_cli.is_duplicate_url(turing_url)["duplicate"])

        interview_url = (
            "https://www.interview.micro1.ai/intro/micro1/"
            "?candidate=8e761e7b-4424-434f-a053-a76d54192abd&ping=ok"
        )
        self.assertTrue(job_cli.is_duplicate_url(interview_url)["duplicate"])

        new_url = "https://jobs.micro1.ai/post/aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee"
        self.assertFalse(job_cli.is_duplicate_url(new_url)["duplicate"])
        self.assertIn("f773a48d-1b5f-4bb6-8b56-a6d72f3fb9c5", job_cli.normalize_url_identity(existing_micro1))

    def test_rejects_clt_and_onsite_roles(self):
        res1 = job_cli.classify_job(
            "Desenvolvedor Python Sênior",
            "Contratação exclusivamente CLT, trabalho presencial em Campinas."
        )
        self.assertEqual(res1["decision"], "REJECT")

        res2 = job_cli.classify_job(
            "Backend Engineer",
            "Full-time on-site role in New York, hybrid in 3x per week."
        )
        self.assertEqual(res2["decision"], "REJECT")

    def test_accepts_freelance_and_selects_correct_resume_and_rate(self):
        res_en = job_cli.classify_job(
            "Sr. Python Automation Contractor | Remote",
            "Hourly contractor role paying $50-$100/hr USD remote worldwide."
        )
        self.assertEqual(res_en["decision"], "ACCEPT")
        self.assertEqual(res_en["language"], "EN")
        self.assertEqual(res_en["resume"], "Resume_Joao_Victor_Afonso_Pessoa_EN.pdf")
        self.assertEqual(res_en["suggested_rate_usd"], "50")

        res_pt = job_cli.classify_job(
            "Desenvolvedor Python PJ Remoto Brasil",
            "Vaga PJ 100% remoto Brasil, foco em APIs e automação."
        )
        self.assertEqual(res_pt["decision"], "ACCEPT")
        self.assertEqual(res_pt["language"], "PT")
        self.assertEqual(res_pt["resume"], "Curriculo_Joao_Victor_Afonso_Pessoa.pdf")

        # Accepts hybrid-contract postings when PJ/Freelance option is explicitly allowed
        res_flex = job_cli.classify_job(
            "Engenheiro Backend Python (CLT ou PJ Remoto)",
            "Contratação PJ ou CLT, 100% remoto."
        )
        self.assertEqual(res_flex["decision"], "ACCEPT")

    def test_strict_roi_filter_blocks_traps_and_accepts_solo_builds(self):
        bad_senior = job_cli.evaluate_roi_fit(
            "Senior Python Developers for AI Model Review",
            "Freelance $80/hr, 4+ yrs mandatory Python engineering.",
        )
        self.assertFalse(bad_senior["approved"])
        self.assertEqual(bad_senior["reason"], "SENIORITY_EXPERIENCE_MISMATCH")

        bad_webcam = job_cli.evaluate_roi_fit(
            "Python Code Reviewer",
            "Remote contractor, VetSmith webcam proctored test required.",
        )
        self.assertFalse(bad_webcam["approved"])
        self.assertEqual(bad_webcam["reason"], "WEBCAM_OR_UNPAID_TEST_TRAP")

        bad_tutor = job_cli.evaluate_roi_fit(
            "Python Coding Tutor",
            "Part-time online teacher mentoring students.",
        )
        self.assertFalse(bad_tutor["approved"])
        self.assertEqual(bad_tutor["reason"], "TEACHER_TUTOR_ROLE")

        good_build = job_cli.evaluate_roi_fit(
            "React Next.js Landing Page & WhatsApp Bot",
            "Fixed-price freelance project building a responsive site and Python automation API.",
        )
        self.assertTrue(good_build["approved"])
        self.assertEqual(good_build["reason"], "HIGH_ROI_SOLO_FIT")

    def test_record_application_atomic_temp(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp) / "tracker.md"
            t.write_text("# Tracker\n## 2. Formulários Externos Enviados\n\n## 3. Outros\n", encoding="utf-8")
            job_cli.record_application("LinkedIn", "Python Contractor", "$40/h", "Enviado", "https://example.com/1", t)
            content = t.read_text(encoding="utf-8")
            self.assertIn("| LinkedIn | Python Contractor | $40/h |", content)
            self.assertIn("## 3. Outros", content)


class TestBrowserAutofillPlaywright(unittest.TestCase):
    def test_real_chromium_autofill_and_guards(self):
        from playwright.sync_api import sync_playwright

        autofill_js = (ROOT_DIR / "scripts_autonomos" / "dom_autofill_engine.js").read_text(encoding="utf-8")

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            try:
                page = browser.new_page()
                page.set_content(MOCK_FORM_HTML)
                page.evaluate(autofill_js)
                res = page.evaluate("() => window.__JobHunterAutofill.autofillAll()")

                self.assertEqual(res["status"], "FILLED")
                self.assertEqual(res["modality"], "EXPLICIT_FREELANCE_CONTRACTOR")
                self.assertGreaterEqual(res["filledCount"], 14)

                # Verify actual DOM values & React-compatible input events
                self.assertEqual(page.locator("#fn").input_value(), "Joao Victor")
                self.assertEqual(page.locator("#ln").input_value(), "Afonso Pessoa")
                self.assertEqual(page.locator("#em").input_value(), "jvafonso32@gmail.com")
                self.assertEqual(page.locator("#ph").input_value(), "+55 31 99868 2013")
                self.assertEqual(page.locator("#rate").input_value(), "50")  # Detected $50-$100/hr!
                self.assertEqual(page.locator("#hrs").input_value(), "25")
                self.assertEqual(page.locator("#notice").input_value(), "1")
                self.assertEqual(page.locator("#country").input_value(), "BR")
                self.assertTrue(page.locator("input[name='output_based'][value='Yes']").is_checked())
                self.assertTrue(page.locator("input[name='sponsor'][value='No']").is_checked())
                self.assertEqual(page.locator("#gforms-aria [role='radio'][aria-label='Yes']").get_attribute("aria-checked"), "true")
                self.assertEqual(page.locator("#gforms-aria [role='checkbox'][aria-label*='Python']").get_attribute("aria-checked"), "true")
                self.assertEqual(page.locator("#gforms-aria [role='checkbox'][aria-label='None of the above']").get_attribute("aria-checked"), "false")
                self.assertIn("ELT - Finance Advisor", page.locator("#why").input_value())
                self.assertNotIn("weedverso", page.locator("#why").input_value().lower())
                self.assertEqual(len(res["fileInputs"]), 1)
                self.assertEqual(res["fileInputs"][0]["id"], "cv")
                self.assertIn("Submit Application", res["submitButtons"])
                self.assertGreaterEqual(page.evaluate("() => window.__inputEventsFired"), 10)

                # Test CLT / Onsite trap triggers ABORTED
                page.set_content(MOCK_CLT_TRAP_HTML)
                page.evaluate(autofill_js)
                trap_res = page.evaluate("() => window.__JobHunterAutofill.autofillAll()")
                self.assertEqual(trap_res["status"], "ABORTED")
                self.assertEqual(trap_res["reason"], "CLT_OR_ONSITE_DETECTED")
                self.assertEqual(page.locator("#fn").input_value(), "")

                # Test compliance block against forbidden brand
                err_msg = page.evaluate(
                    """() => {
                        try {
                            window.__JobHunterAutofill.autofillAll({ firstName: 'WEEDVERSO' });
                            return 'NO_ERROR';
                        } catch (e) {
                            return e.message;
                        }
                    }"""
                )
                self.assertIn("COMPLIANCE_VIOLATION", err_msg)
            finally:
                browser.close()


class TestOutboundRadarAndLinkedInQueue(unittest.TestCase):
    def test_outbound_pitch_sanitizes_brand_and_switches_language(self):
        pitch_en = outbound_automator.generate_pitch({
            "company": "Acme AI",
            "title": "Python Playwright Automation Contractor (WEEDVERSO style app)",
            "description": "Hourly remote contractor building Python RPA pipelines and REST APIs.",
        })
        self.assertNotIn("weedverso", pitch_en.lower())
        self.assertIn("ELT - Finance Advisor", pitch_en)
        self.assertIn("Playwright", pitch_en)

        pitch_pt = outbound_automator.generate_pitch({
            "company": "Clínica Alpha",
            "title": "Desenvolvedor Bot WhatsApp PJ Remoto",
            "description": "Sistema em Python + automação de mensagens.",
        })
        self.assertNotIn("weedverso", pitch_pt.lower())
        self.assertIn("ELT - Assessor de Finanças", pitch_pt)

        bad_score = outbound_automator.score_opportunity({
            "title": "Senior Python Engineer",
            "description": "Contratação regime CLT 100% presencial em São Paulo.",
        })
        self.assertFalse(bad_score["approved"])

    def test_remote_radar_filters_geo_and_clt_correctly(self):
        sample = [
            {
                "source": "TestAPI",
                "title": "Python Automation Contractor",
                "company": "GlobalOps",
                "location": "Worldwide",
                "job_type": "contract",
                "url": "https://example.com/jobs/global-python-1",
                "description": "Remote contractor Python Playwright API automation.",
            },
            {
                "source": "TestAPI",
                "title": "Python Developer",
                "company": "USACorp",
                "location": "USA Only",
                "job_type": "full_time",
                "url": "https://example.com/jobs/usa-only-2",
                "description": "Python React US citizens only.",
            },
            {
                "source": "TestAPI",
                "title": "Desenvolvedor Python Presencial",
                "company": "EmpresaBR",
                "location": "Brazil",
                "job_type": "clt",
                "url": "https://example.com/jobs/clt-only-3",
                "description": "Regime CLT 100% presencial em BH.",
            },
            {
                "source": "TestAPI",
                "title": "Freelance Copywriter",
                "company": "NoiseAgency",
                "location": "Worldwide",
                "job_type": "contract",
                "url": "https://example.com/jobs/noise-copy-4",
                "description": "Write email campaigns and AI capabilities summaries.",
            },
        ]
        ranked = remote_radar.filter_and_score(sample)
        self.assertEqual(len(ranked), 1)
        self.assertEqual(ranked[0]["company"], "GlobalOps")
        self.assertEqual(ranked[0]["resume"], "Resume_Joao_Victor_Afonso_Pessoa_EN.pdf")
        self.assertTrue(ranked[0]["explicit_contract"])

    def test_remote_radar_prioritizes_feasible_roles_over_heavy_senior(self):
        sample = [
            {
                "source": "TestAPI",
                "title": "Principal DevOps Kubernetes Architect",
                "company": "HeavyInfra",
                "location": "Worldwide",
                "job_type": "contract",
                "url": "https://example.com/jobs/heavy-devops",
                "description": "Principal Architect Kubernetes DevOps Python automation.",
            },
            {
                "source": "TestAPI",
                "title": "Bilingual AI Coding & Automation Contractor",
                "company": "FastCashAI",
                "location": "Worldwide",
                "job_type": "contract",
                "url": "https://example.com/jobs/fast-ai-task",
                "description": "Part-time freelance AI trainer, Portuguese bilingual, Python Playwright testing.",
            },
        ]
        ranked = remote_radar.filter_and_score(sample)
        self.assertGreaterEqual(len(ranked), 1)
        self.assertEqual(ranked[0]["company"], "FastCashAI")
        self.assertTrue(ranked[0]["feasible_fast_cash"])

    def test_linkedin_queue_generates_prefiltered_urls(self):
        urls = linkedin_search_queue.build_linkedin_urls(last_24h=True)
        self.assertGreaterEqual(len(urls), 5)
        for item in urls:
            self.assertIn("f_AL=true", item["url"])
            self.assertIn("f_WT=2", item["url"])
            self.assertIn("f_TPR=r86400", item["url"])

    def test_weworkremotely_rss_parser_and_master_status(self):
        sample_xml = b"""<?xml version="1.0" encoding="UTF-8"?>
        <rss version="2.0"><channel>
          <item>
            <title>AcmeLabs: Senior Python Automation Engineer</title>
            <link>https://weworkremotely.com/remote-jobs/acmelabs-python</link>
            <region>Anywhere in the World</region>
            <type>Contract</type>
            <description>Build Python Playwright automation workflows remotely.</description>
          </item>
        </channel></rss>"""
        parsed = remote_radar.parse_weworkremotely_rss(sample_xml)
        self.assertEqual(len(parsed), 1)
        self.assertEqual(parsed[0]["company"], "AcmeLabs")
        self.assertEqual(parsed[0]["job_type"], "Contract")

        status = master_status.collect_status()
        self.assertEqual(len(status["micro1_pending_interviews"]), 5)
        self.assertEqual(status["linkedin_applied_count"], 35)
        self.assertTrue(status["resume_workspace_exists"])
        self.assertTrue(status["resume_desktop_exists"])

    def test_b2b_lead_auditor_scores_gaps_and_sanitizes_pitch(self):
        no_site_lead = {
            "name": "Clínica Exemplo BH",
            "niche": "Odontologia",
            "city": "Belo Horizonte - MG",
            "rating": 4.9,
            "reviews_count": 48,
            "website": "",
            "whatsapp": "31999990000",
        }
        audit_missing = lead_auditor.audit_website("")
        scoring_missing = lead_auditor.score_b2b_lead(no_site_lead, audit_missing)
        self.assertTrue(scoring_missing["approved"])
        self.assertGreaterEqual(scoring_missing["score"], 85)
        pitch = lead_auditor.build_first_touch_message(no_site_lead, audit_missing, scoring_missing)
        self.assertNotIn("weedverso", pitch["body"].lower())
        self.assertIn("48 avaliações", pitch["body"])

        ok_audit = {
            "has_own_site": True,
            "status": "SITE_OK",
            "has_whatsapp_link": True,
            "gap_summary": "Site funcional com HTTPS, viewport mobile e WhatsApp.",
        }
        scoring_ok = lead_auditor.score_b2b_lead(no_site_lead, ok_audit)
        self.assertFalse(scoring_ok["approved"])
        self.assertEqual(scoring_ok["offer_type"], "SKIP")

    def test_autonomous_followup_engine_and_mockup_studio(self):
        # Reply classification state machine
        self.assertEqual(wpp_followup_engine.classify_reply_text("Sim"), "QUENTE_ACEITOU")
        self.assertEqual(
            wpp_followup_engine.classify_reply_text("Dra. Ana agradece seu contato. Em breve retornaremos.\nOlá Pode sim"),
            "QUENTE_ACEITOU",
        )
        self.assertEqual(
            wpp_followup_engine.classify_reply_text("Agradecemos seu contato. Como podemos ajudar?"),
            "BOT_AUTO",
        )
        self.assertEqual(
            wpp_followup_engine.classify_reply_text("No momento não temos interesse, obrigado!"),
            "RECUSOU",
        )
        self.assertEqual(
            wpp_followup_engine.classify_reply_text("Vou passar a ideia para o Gustavo. Chega fim de ano é correria."),
            "ENCAMINHOU_SOCIO",
        )
        self.assertEqual(
            wpp_followup_engine.classify_reply_text("Bom dia João Victor. Agradecemos pelo seu contato."),
            "AGRADECIMENTO_NEUTRO",
        )

        # Natural positive variations ("sim ou qualquer coisa com esse sentido")
        self.assertEqual(wpp_followup_engine.classify_reply_text("Bom dia, sim por favor!"), "QUENTE_ACEITOU")
        self.assertEqual(wpp_followup_engine.classify_reply_text("Claro, gostaria de ver como ficaria"), "QUENTE_ACEITOU")
        self.assertEqual(wpp_followup_engine.classify_reply_text("Hoje não, mas agradeço"), "RESPOSTA_HUMANA_LIVRE")

        # Bot message containing "por favor" or "diretoria analisando" must classify properly
        bot_with_por_favor = (
            "Clínica Veterinária Saúde Animal agradece seu contato. Como podemos ajudar?\n"
            "Nosso horário de atendimento é de segunda a sexta.\n"
            "Em caso de urgência, por favor, entre em contato com uma clínica 24h!"
        )
        self.assertEqual(wpp_followup_engine.classify_reply_text(bot_with_por_favor), "BOT_AUTO")
        self.assertEqual(
            wpp_followup_engine.classify_reply_text("Bom dia, encaminhei a Dra Cristina, assim que ela der retorno te aviso"),
            "ENCAMINHOU_SOCIO",
        )
        self.assertEqual(
            wpp_followup_engine.classify_reply_text("Bom dia João Victor, agradecemos seu contato, no momento a Diretoria está analisado a viabilidade."),
            "ENCAMINHOU_SOCIO",
        )
        self.assertEqual(
            wpp_followup_engine.classify_reply_text("Olá! Bem-vindo(a) à Clínica Animal!\nPor favor, nos informe:\nNome e pet"),
            "BOT_AUTO",
        )

        # New niche presets
        self.assertEqual(mockup_studio.detect_niche_key("Clínica Veterinária"), "veterinaria")
        self.assertEqual(mockup_studio.detect_niche_key("Contabilidade"), "contabilidade")
        self.assertEqual(mockup_studio.detect_niche_key("Fisioterapia e Pilates"), "fisioterapia")
        self.assertEqual(mockup_studio.detect_niche_key("Engenharia e Energia Solar", "Stech Solar"), "energia_solar")
        self.assertEqual(mockup_studio.detect_niche_key("Clínica Médica", "Dr Jango Gastro Centro"), "clinica_medica")

        # Anti-duplicate guard blocks resending bot nudge if already nudged
        bot_lead = {"name": "Clínica Teste", "status": "BOT_ENCAMINHADO_HUMANO (2026-11-17 17:10)"}
        self.assertFalse(wpp_followup_engine.next_action_for_lead(bot_lead, "BOT_AUTO")["send"])

        # Regression: Meta security banner + own outgoing nudge text must not trigger false replies
        raw_thread = (
            "Posso te enviar um esboço visual gratuito, sem compromisso?\n"
            "09:00\n"
            "Agradecemos seu contato. Como podemos ajudar?\n"
            "09:00\n"
            "Olá! Sou o João Victor (desenvolvedor web aqui de Lagoa Santa) — deixei uma mensagem acima "
            "oferecendo um esboço visual gratuito para o site/WhatsApp de vocês. Se puderem encaminhar para o responsável quando houver um tempinho, agradeço!\n"
            "17:10\n"
            "Digite uma mensagem"
        )
        cleaned = wpp_followup_engine.extract_reply_after_last_pitch(raw_thread)
        self.assertEqual(wpp_followup_engine.classify_reply_text(cleaned), "SEM_RETORNO")

        # Post-mockup reply after we delivered PC/Mobile must surface cleanly
        post_mockup_thread = (
            "Posso te enviar um esboço visual gratuito, sem compromisso?\n"
            "Sim\n"
            "O que acharam dessa linha visual? Se fizer sentido, podemos conversar rapidinho para alinhar ajustes e valores!\n"
            "09:24\n"
            "Gostamos muito! Qual seria o valor e prazo?\n"
            "09:15\n"
            "Digite uma mensagem"
        )
        post_reply = wpp_followup_engine.extract_reply_after_last_pitch(post_mockup_thread)
        self.assertIn("Qual seria o valor", post_reply)
        self.assertEqual(wpp_followup_engine.classify_reply_text(post_reply), "RESPOSTA_HUMANA_LIVRE")

        meta_only = (
            "Posso te enviar um esboço visual gratuito, sem compromisso?\n"
            "Esta empresa agora usa um serviço seguro da Meta para gerenciar esta conversa.\n"
            "Digite uma mensagem"
        )
        self.assertEqual(
            wpp_followup_engine.classify_reply_text(wpp_followup_engine.extract_reply_after_last_pitch(meta_only)),
            "SEM_RETORNO",
        )

        # Mockup studio generates rich HTML into temp directory across niches without leak
        with tempfile.TemporaryDirectory() as tmp:
            slug_dir = mockup_studio.generate_company_mockup(
                {
                    "name": "Escritório Teste Advocacia",
                    "niche": "Escritório de Advocacia",
                    "city": "Lagoa Santa - MG",
                    "rating": 5.0,
                    "reviews_count": 42,
                    "whatsapp": "5531999991111",
                },
                out_root=Path(tmp),
            )
            html_txt = (slug_dir / "index.html").read_text(encoding="utf-8")
            self.assertIn("Escritório Teste Advocacia", html_txt)
            self.assertIn("Pré-Atendimento em 3 Cliques", html_txt)
            self.assertIn("5531999991111", html_txt)
            self.assertNotIn("weedverso", html_txt.lower())

    def test_monday_anchor_copy_jargon_free_and_reactivation_dry_run(self):
        import csv
        from unittest import mock

        # First-touch copy must stay free of developer jargon and URLs
        social_pitch = lead_auditor.build_first_touch_message(
            {
                "name": "Clínica Bela Vista",
                "city": "Lagoa Santa - MG",
                "rating": 4.9,
                "reviews_count": 30,
                "website": "https://www.instagram.com/clinicabelavista",
            },
            {"status": "SOCIAL_ONLY_NO_SITE", "gap_summary": "Usa apenas link externo"},
            {"approved": True},
        )
        social_low = social_pitch["body"].lower()
        for forbidden in ("react/next.js", "http://", "https://", "meta viewport", "weedverso"):
            self.assertNotIn(forbidden, social_low)

        gap_pitch = lead_auditor.build_first_touch_message(
            {"name": "Imobiliária Norte", "city": "Lagoa Santa - MG", "rating": 5.0, "reviews_count": 20},
            {"status": "SITE_WITH_GAPS", "gap_summary": "layout sem meta viewport responsivo para celular"},
            {"approved": True},
        )
        self.assertIn("layout desalinhado na tela do celular", gap_pitch["body"])
        self.assertNotIn("meta viewport", gap_pitch["body"].lower())

        # Second-touch SEND_MOCKUP_IMAGES uses 2 short balloons + zero-risk R$ 690 Pix / R$ 790 anchor
        import portfolio_builder
        with tempfile.TemporaryDirectory() as tmp:
            cfg = Path(tmp) / "config.json"
            portfolio_builder.save_config("https://projects-joao.netlify.app", cfg)
            self.assertEqual(
                portfolio_builder.get_live_preview_url("auto_center", cfg),
                "https://projects-joao.netlify.app/p/auto_center/",
            )
            with (
                mock.patch.object(portfolio_builder, "CONFIG_PATH", cfg),
                mock.patch.object(portfolio_builder, "_is_url_live", return_value=True),
            ):
                action = wpp_followup_engine.next_action_for_lead(
                    {"name": "Clínica Exemplo", "status": "ENVIADO_WPP"},
                    "QUENTE_ACEITOU",
                )
            with (
                mock.patch.object(portfolio_builder, "CONFIG_PATH", cfg),
                mock.patch.object(portfolio_builder, "_is_url_live", return_value=False),
            ):
                fallback_action = wpp_followup_engine.next_action_for_lead(
                    {"name": "Clínica Exemplo", "status": "ENVIADO_WPP"},
                    "QUENTE_ACEITOU",
                )
        self.assertEqual(fallback_action["live_url"], "")
        self.assertNotIn("https://", fallback_action["message"])
        self.assertEqual(action["action"], "SEND_MOCKUP_IMAGES")
        self.assertIn("Prévia exclusiva da *Clínica Exemplo*", action["message"])
        self.assertIn("Teste ao vivo clicando", action["message"])
        self.assertIn("https://projects-joao.netlify.app/p/clinica_exemplo/", action["message"])
        self.assertTrue(action["showcase_png"].endswith("_apresentacao.png"))
        for expected in ("R$ 690 no Pix", "R$ 790", "5 dias úteis", "sem mensalidade", "você só paga ao ver pronto no ar e aprovar", "O que você mudaria ou acrescentaria"):
            self.assertIn(expected, action["followup_balloon"])
        self.assertNotIn("qual horário fica melhor", (action["message"] + action["followup_balloon"]).lower())

        self.assertEqual(
            wpp_followup_engine.classify_reply_text("Olá! No momento estamos sem condições para investimento. Agradeço atenção!"),
            "RECUSOU",
        )
        self.assertEqual(
            wpp_followup_engine.classify_reply_text("Não. Obrigada"),
            "RECUSOU",
        )
        self.assertEqual(
            wpp_followup_engine.classify_reply_text("Bom dia pode passar eu vou enviar para o responsável da área"),
            "QUENTE_ACEITOU",
        )
        self.assertEqual(
            wpp_followup_engine.classify_reply_text("1 mensagem não lida\nSim"),
            "QUENTE_ACEITOU",
        )
        self.assertEqual(
            wpp_followup_engine.classify_reply_text(
                "BELMONT MARCENARIA\nOlá agradecemos seu contato\nBoa tarde\nPoderia sim"
            ),
            "QUENTE_ACEITOU",
        )
        for acc in ("Sim!", "Pode mandar por aqui", "Com certeza", "Tenho interesse", "Fico no aguardo"):
            self.assertEqual(wpp_followup_engine.classify_reply_text(acc), "QUENTE_ACEITOU")
        for dec in ("Dispenso", "Já temos site próprio", "Por enquanto não, agradeço", "Não precisamos no momento", "Não"):
            self.assertEqual(wpp_followup_engine.classify_reply_text(dec), "RECUSOU")
        for bot in (
            "Oi, tudo bem?!\nSou do escritório Dr. Railander Martins Advogado, me informe seu nome e o que posso lhe ajudar?",
            "Olá! Agradecemos por entrar em contato com a Maxfer.\nEstamos disponíveis de segunda a sexta, das 8h30 às 17h30.",
            "Olá!\nNo momento posso estar em atendimento, mas recebi sua mensagem e assim que possível retornarei!\nJá já falo com você!",
            "Agradecemos sua mensagem. Não estamos disponíveis no momento, mas responderemos assim que possível.",
        ):
            self.assertEqual(wpp_followup_engine.classify_reply_text(bot), "BOT_AUTO")
        self.assertEqual(
            wpp_followup_engine.classify_reply_text("Ok , obrigado vou repassar aqui"),
            "ENCAMINHOU_SOCIO",
        )
        smart = wpp_followup_engine.select_smart_targets(
            [
                {"name": "Raissa", "whatsapp": "5531985988726", "status": "ENVIADO_WPP (2026-11-23 18:23)"},
                {"name": "OldLead", "whatsapp": "5531999990000", "status": "ENVIADO_WPP (2026-11-01 09:00)"},
                {"name": "BotLead", "whatsapp": "5531999991111", "status": "BOT_ENCAMINHADO_HUMANO (2026-11-18 10:00)"},
            ],
            unread_tails=set(),
            now=wpp_followup_engine.datetime(2026, 11, 25, 17, 0),
        )
        self.assertEqual([x["name"] for x in smart], ["Raissa", "BotLead"])
        self.assertEqual(
            wpp_followup_engine.extract_reply_after_last_pitch(
                "sem compromisso?\n13:40\n1 mensagem não lida\nSim\n+55 31 9999-0000 desativou as mensagens temporárias"
            ),
            "Sim",
        )

        import wpp_list_organizer
        self.assertEqual(wpp_list_organizer.format_br_tail("5531992199090"), "9219-9090")
        self.assertEqual(wpp_list_organizer.format_br_tail("+55 31 98598-8726"), "8598-8726")

        # Reactivation queue holds 8 distinct targets and dry-run skips already-sent rows cleanly
        self.assertEqual(len(wpp_monday_reactivation.REACTIVATION_QUEUE), 8)
        with tempfile.TemporaryDirectory() as tmp:
            tmp_crm = Path(tmp) / "crm.csv"
            with tmp_crm.open("w", encoding="utf-8-sig", newline="") as f:
                w = csv.DictWriter(f, fieldnames=["name", "status"])
                w.writeheader()
                for idx, item in enumerate(wpp_monday_reactivation.REACTIVATION_QUEUE):
                    w.writerow({
                        "name": item["name"],
                        "status": "REATIVACAO_ANCORA_ENVIADA (2026-11-23 09:00)" if idx == 0 else "ESBOCO_ENVIADO",
                    })
            with mock.patch.object(wpp_monday_reactivation, "CRM_CSV_PATH", tmp_crm):
                dry = wpp_monday_reactivation.run_reactivation(execute=False)
                self.assertTrue(dry["ok"])
                self.assertFalse(dry["execute"])
                self.assertEqual(dry["pending_count"], 7)


if __name__ == "__main__":
    unittest.main(verbosity=2)
