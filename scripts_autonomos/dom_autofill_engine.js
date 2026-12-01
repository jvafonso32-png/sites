/**
 * Deterministic React-Safe DOM Autofill & Compliance Guard for Job Applications.
 * Zero external dependencies. Runs inside webview_browser or Playwright page.evaluate().
 */
(() => {
  const DEFAULT_QA = {
    firstName: "Joao Victor",
    lastName: "Afonso Pessoa",
    fullName: "Joao Victor Afonso Pessoa",
    email: "jvafonso32@gmail.com",
    phoneE164: "+55 31 99868 2013",
    phoneDigits: "5531998682013",
    country: "Brazil",
    location: "Belo Horizonte, Minas Gerais",
    linkedin: "https://www.linkedin.com/in/joao-victor-afonso-pessoa-343969341/",
    github: "https://github.com/jvafonso32-png",
    yearsExperience: "3",
    noticeDays: "1",
    hoursPerWeek: "25",
    hourlyRateUSD: "35",
    portfolio: "https://github.com/jvafonso32-png (GitHub profile and repositories) | LinkedIn: https://www.linkedin.com/in/joao-victor-afonso-pessoa-343969341/",
    mentoring: "Mentored peers on Python automation, Playwright scripting, and REST API integrations, and authored internal technical documentation and onboarding guides.",
    openWhy: "I'm a Full-Stack and Automation Engineer (~3 years of experience with Python REST APIs, Playwright RPA, React 18, and SQLite) with ANBIMA CPA-20 precision. Projects like ELT - Finance Advisor and WhatsApp/Evolution API integrations show my focus on reliable, tested systems. I work best in async contractor/freelance setups delivering measurable engineering outcomes.",
    openProject: "Built ELT - Finance Advisor (Full-Stack PWA + Python HTTP API with thread-safe RLock and HMAC/SHA-256 + Telegram/Alexa integrations) and a commercial WhatsApp automation pipeline using Evolution API, Python intent parsing, and SQLite."
  };

  function setNativeValue(el, value) {
    if (!el || value === undefined || value === null) return false;
    const tag = el.tagName ? el.tagName.toLowerCase() : "";
    const proto = tag === "textarea"
      ? window.HTMLTextAreaElement.prototype
      : tag === "select"
        ? window.HTMLSelectElement.prototype
        : window.HTMLInputElement.prototype;
    const descriptor = Object.getOwnPropertyDescriptor(proto, "value");
    if (descriptor && typeof descriptor.set === "function") {
      descriptor.set.call(el, String(value));
    } else {
      el.value = String(value);
    }
    el.dispatchEvent(new Event("input", { bubbles: true }));
    el.dispatchEvent(new Event("change", { bubbles: true }));
    el.dispatchEvent(new Event("blur", { bubbles: true }));
    return true;
  }

  function extractFieldLabel(el) {
    const parts = [];
    if (el.getAttribute("aria-label")) parts.push(el.getAttribute("aria-label"));
    if (el.getAttribute("placeholder")) parts.push(el.getAttribute("placeholder"));
    if (el.getAttribute("name")) parts.push(el.getAttribute("name"));
    if (el.id) {
      const lbl = document.querySelector(`label[for="${CSS.escape(el.id)}"]`);
      if (lbl) parts.push(lbl.innerText || lbl.textContent || "");
    }
    const isChoice = el.type === "radio" || el.type === "checkbox";
    const container = isChoice
      ? el.closest("[role='listitem'], fieldset, .form-group, .field") || el.parentElement?.parentElement
      : el.closest("label, [role='listitem'], .form-group, .field, div");
    if (container) {
      parts.push((container.innerText || container.textContent || "").slice(0, 260));
    }
    return parts.join(" | ").toLowerCase().replace(/\s+/g, " ").trim();
  }

  function classifyModality(text) {
    const t = (text || "").toLowerCase();
    const cltReject = /\b(exclusivamente\s+clt|regime\s+clt|contrata[çc][ãa]o\s+clt|full[- ]time\s+on[- ]site|100%\s+presencial|presencial\s+em|on[- ]site\s+only)\b/i;
    const hybridReject = /\b(h[íi]brido\s+em|hybrid\s+in|3x\s+na\s+semana\s+presencial)\b/i;
    const allowed = /\b(freelance|freelancer|contractor|pj|pessoa\s+jur[íi]dica|b2b|hourly|per\s+hour|por\s+hora|part[- ]time|contract|task[- ]based|ai\s+trainer|code\s+reviewer)\b/i;
    if ((cltReject.test(t) || hybridReject.test(t)) && !allowed.test(t)) {
      return { allowed: false, reason: "CLT_OR_ONSITE_DETECTED" };
    }
    return { allowed: true, reason: allowed.test(t) ? "EXPLICIT_FREELANCE_CONTRACTOR" : "NEUTRAL_REMOTE" };
  }

  function assertSafeText(text) {
    if (/weedverso/i.test(text || "")) {
      throw new Error("COMPLIANCE_VIOLATION: Forbidden token detected in form payload.");
    }
  }

  function autofillAll(customQA = {}) {
    const qa = { ...DEFAULT_QA, ...customQA };
    Object.values(qa).forEach((v) => assertSafeText(String(v)));

    const pageText = document.body ? document.body.innerText : "";
    const modality = classifyModality(pageText);
    if (!modality.allowed) {
      return { status: "ABORTED", reason: modality.reason, filled: [] };
    }

    // Detect senior $50-$100/hr rate context if present on page
    const isSeniorRate = /\$50\s*[-–to]+\s*\$?100/i.test(pageText);
    const rateToUse = isSeniorRate && !customQA.hourlyRateUSD ? "50" : qa.hourlyRateUSD;

    const filled = [];
    const inputs = Array.from(document.querySelectorAll("input, textarea, select")).filter(
      (el) => !el.disabled && el.type !== "hidden" && el.type !== "file" && el.type !== "submit"
    );

    for (const el of inputs) {
      const label = extractFieldLabel(el);
      const tag = el.tagName.toLowerCase();

      if (el.type === "radio" || el.type === "checkbox") {
        const optText = ((el.value || "") + " " + (el.getAttribute("aria-label") || "") + " " + (el.closest("label")?.innerText || "")).toLowerCase();
        const isYes = /\b(yes|sim|true)\b/.test(optText);
        const isNo = /\b(no|n[ãa]o|false)\b/.test(optText);
        if (/sponsor|visa/.test(label) && isNo && !el.checked) {
          el.click();
          filled.push({ field: label.slice(0, 50), value: "No (clicked)" });
        } else if (/(output[- ]based|24[- ]?48h|24h|authoriz|committ?ment|rate|hours|confirm)/.test(label) && isYes && !el.checked) {
          el.click();
          filled.push({ field: label.slice(0, 50), value: "Yes (clicked)" });
        }
        continue;
      }

      if (tag === "select") {
        const target = /country|pa[íi]s/.test(label) ? "brazil" : /english|ingl[êe]s/.test(label) ? "fluent" : null;
        if (target) {
          const opt = Array.from(el.options).find((o) => (o.text + " " + o.value).toLowerCase().includes(target));
          if (opt) {
            setNativeValue(el, opt.value);
            filled.push({ field: label.slice(0, 50), value: opt.text });
          }
        }
        continue;
      }

      // Skip already-filled inputs unless empty
      if (el.value && el.value.trim().length > 0) continue;

      let val = null;
      if (/first\s*name|primeiro\s*nome/.test(label)) val = qa.firstName;
      else if (/last\s*name|sobrenome/.test(label)) val = qa.lastName;
      else if (/\bname\b|nome\s*completo/.test(label)) val = qa.fullName;
      else if (/e-?mail/.test(label)) val = qa.email;
      else if (/phone|whatsapp|contact\s*no|celular|telefone/.test(label)) val = /contact\s*no|digits/.test(label) ? qa.phoneDigits : qa.phoneE164;
      else if (/linkedin/.test(label)) val = qa.linkedin;
      else if (/github|portfolio|open\s*source|reposit/.test(label)) val = /portfolio|open\s*source/.test(label) ? qa.portfolio : qa.github;
      else if (/country|pa[íi]s/.test(label)) val = qa.country;
      else if (/location|city|cidade|endere[çc]o/.test(label)) val = qa.location;
      else if (/hourly\s*rate|usd|pretens[ãa]o|valor.*hora/.test(label)) val = rateToUse;
      else if (/hours\s*(per|\/)\s*week|horas.*semana/.test(label)) val = qa.hoursPerWeek;
      else if (/soon.*start|notice|dias\s*para\s*iniciar/.test(label)) val = qa.noticeDays;
      else if (/years.*experience|anos.*experi|software\s*development\s*experience/.test(label)) val = qa.yearsExperience;
      else if (/teach|mentor|instructor|docencia/.test(label)) val = qa.mentoring;
      else if (tag === "textarea" && /(why\s*(do\s*you|are\s*you|this\s*role)|motivation|interest|about\s*you|cover\s*letter|summary)/.test(label)) val = qa.openWhy;
      else if (tag === "textarea" && /(project|built|challeng|achieve|proud|technical\s*background)/.test(label)) val = qa.openProject;

      if (val !== null) {
        assertSafeText(val);
        setNativeValue(el, val);
        filled.push({ field: label.slice(0, 50), value: val });
      }
    }

    // Handle Google Forms & custom ARIA radio/checkbox groups (div[role="radio"], div[role="checkbox"])
    const ariaChoices = Array.from(document.querySelectorAll('[role="radio"], [role="checkbox"]'));
    for (const el of ariaChoices) {
      if (el.getAttribute("aria-checked") === "true") continue;
      const item = el.closest('[role="listitem"], fieldset, .form-group, .field');
      const questionText = (item ? (item.innerText || item.textContent || "") : "").toLowerCase();
      const optText = (
        (el.getAttribute("aria-label") || "") + " " +
        (el.getAttribute("data-value") || "") + " " +
        (el.innerText || "")
      ).toLowerCase().trim();

      const isYes = /\b(yes|sim|true)\b/.test(optText);
      const isNo = /\b(no|n[ãa]o|false)\b/.test(optText);
      const isSkillMatch = el.getAttribute("role") === "checkbox" &&
        /\b(python|javascript|typescript|react|git|docker|rest|api|testing|unit test|github|codebase)\b/.test(optText);

      if (/sponsor|visa/.test(questionText) && isNo) {
        el.click();
        filled.push({ field: questionText.slice(0, 50), value: "ARIA No (clicked)" });
      } else if (/(output[- ]based|24[- ]?48h|24h|authoriz|committ?ment|rate|hours|confirm)/.test(questionText) && isYes) {
        el.click();
        filled.push({ field: questionText.slice(0, 50), value: "ARIA Yes (clicked)" });
      } else if (isSkillMatch) {
        el.click();
        filled.push({ field: optText.slice(0, 50), value: "ARIA Skill (checked)" });
      }
    }

    const fileInputs = Array.from(document.querySelectorAll('input[type="file"]')).map((f, idx) => ({
      index: idx,
      id: f.id || null,
      name: f.name || null,
      accept: f.accept || null
    }));

    const submitButtons = Array.from(document.querySelectorAll('button, input[type="submit"]'))
      .filter((b) => /(submit|enviar|next|avancar|avançar|apply|continuar)/i.test((b.innerText || b.value || "").trim()))
      .map((b) => (b.innerText || b.value || "").trim())
      .slice(0, 6);

    return {
      status: "FILLED",
      modality: modality.reason,
      filledCount: filled.length,
      filled,
      fileInputs,
      submitButtons
    };
  }

  window.__JobHunterAutofill = {
    autofillAll,
    classifyModality,
    assertSafeText,
    setNativeValue
  };

  return window.__JobHunterAutofill;
})();
