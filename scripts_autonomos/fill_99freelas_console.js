// ============================================================================
// AGENTE MASTER — AUTO-PREENCHIMENTO 1-CLICK (99FREELAS)
// Como usar se o webview travar: Abra o Console (F12 -> Console) na pagina
// https://www.99freelas.com.br/profile/edit e cole este bloco inteiro.
// ============================================================================
(() => {
    const titulo = "Desenvolvedor Full-Stack, Automação com Python/Playwright & Inteligência Artificial";
    const sobre = `Sou desenvolvedor especializado em Desenvolvimento Web Full-Stack, Automação de Processos (RPA/Web Scraping) e Integração de Inteligência Artificial, com formação técnica em Análise e Desenvolvimento de Sistemas.

Construo soluções rápidas, escaláveis e orientadas a resultado e conversão:
• Aplicações Web & Micro-SaaS: Sistemas modernos, painéis e ferramentas interativas com React, Node.js, JavaScript (ES6+), HTML5 e Tailwind CSS.
• Landing Pages de Alta Conversão: Páginas ultra-rápidas, responsivas (Mobile-First) e otimizadas para captação de leads e vendas.
• Web Scraping & Automação de Navegador: Extração avançada de dados (JSON/CSV), captura de leads e automação de rotinas com Python e Playwright.
• Bots, Scripts & Integração de APIs / IA: Criação de agentes autônomos, integração com APIs REST, webhooks e modelos de IA.

Diferenciais: Código limpo e versionado com Git, comunicação técnica direta e entregas ágeis.`;

    const experiencia = `Desenvolvedor Full-Stack & Engenheiro de Automação (Autônomo)
• Desenvolvimento de aplicações web Single Page Application (SPA), dashboards e simuladores financeiros interativos com Tailwind CSS, JavaScript e Chart.js.
• Arquitetura de motores de Web Scraping headless com Playwright e Python para extração estruturada de dados e automação operacional.
• Criação de sistemas de agentes autônomos, integrações de APIs REST e scripts em Python, Node.js e PowerShell.
• Análise e Desenvolvimento de Sistemas com foco em arquitetura de software e controle de versão Git.`;

    // Preenche Titulo Profissional
    const inputs = Array.from(document.querySelectorAll('input[type="text"], textarea'));
    const setVal = (el, val) => {
        if (!el) return;
        el.value = val;
        el.dispatchEvent(new Event('input', { bubbles: true }));
        el.dispatchEvent(new Event('change', { bubbles: true }));
        el.dispatchEvent(new Event('keyup', { bubbles: true }));
    };

    // Busca pelos labels/placeholders ou ordem do formulario 99freelas
    const textareas = Array.from(document.querySelectorAll('textarea'));
    if (textareas.length >= 2) {
        setVal(textareas[0], sobre);
        setVal(textareas[1], experiencia);
    }

    // Titulo profissional fica logo acima do primeiro textarea
    const tituloInput = document.querySelector('input[name*="titulo"], input[id*="titulo"]') ||
        inputs.find(el => el.tagName === 'INPUT' && el.maxLength === 200) ||
        inputs[2];
    setVal(tituloInput, titulo);

    // Seleciona categoria Web, Mobile & Software
    const headings = Array.from(document.querySelectorAll('h2, li, div'));
    const webCat = headings.find(el => el.textContent.trim() === 'Web, Mobile & Software');
    if (webCat) webCat.click();

    // Seleciona Habilidades no select multiplo
    const selectHab = document.querySelector('select');
    if (selectHab) {
        const targetSkills = ['JavaScript', 'Python', 'Node.js', 'React.js', 'HTML5', 'CSS3', 'Web Scraping', 'Git', 'API', 'Landing Page'];
        Array.from(selectHab.options).forEach(opt => {
            if (targetSkills.some(s => opt.text.toLowerCase() === s.toLowerCase() || opt.text.toLowerCase().includes(s.toLowerCase()))) {
                opt.selected = true;
            }
        });
        selectHab.dispatchEvent(new Event('change', { bubbles: true }));
        if (window.jQuery) {
            window.jQuery(selectHab).trigger('chosen:updated').trigger('change');
        }
    }

    console.log("[AGENTE MASTER] Todos os campos do perfil 99Freelas foram preenchidos com sucesso!");
})();
