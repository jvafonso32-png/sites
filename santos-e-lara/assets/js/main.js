const CASES = [
  {
    id: 'leilao',
    label: 'Quero arrematar (ou já arrematei) um imóvel em leilão',
    area: 'Leilões de imóveis',
    help: 'Analisamos edital, matrícula e dívidas antes do lance e cuidamos de tudo depois da arrematação.',
    docs: [
      'Link ou cópia do edital',
      'Matrícula do imóvel, se tiver',
      'Auto de arrematação, se já arrematou'
    ],
    msg: 'Olá! Vim pelo site e quero orientação sobre leilão de imóveis.'
  },
  {
    id: 'usucapiao',
    label: 'Tenho a posse, mas não tenho a escritura',
    area: 'Usucapião e regularização',
    help: 'Avaliamos se o seu caso cabe usucapião em cartório, que costuma ser mais rápida, ou na Justiça.',
    docs: [
      'Contrato de compra, recibos ou cessão de direitos',
      'Contas e IPTU no seu nome',
      'Fotos e endereço completo do imóvel'
    ],
    msg: 'Olá! Vim pelo site. Tenho a posse de um imóvel, mas não tenho a escritura.'
  },
  {
    id: 'inventario',
    label: 'Um familiar faleceu e deixou bens',
    area: 'Inventários e sucessões',
    help: 'Explicamos o caminho mais simples para o inventário e os prazos que evitam multa no imposto.',
    docs: [
      'Certidão de óbito',
      'Documentos dos herdeiros',
      'Documentos dos bens (matrículas, veículos, contas)'
    ],
    msg: 'Olá! Vim pelo site. Um familiar faleceu e preciso de orientação sobre inventário.'
  },
  {
    id: 'contrato',
    label: 'Vou comprar, vender ou alugar um imóvel',
    area: 'Contratos imobiliários',
    help: 'Conferimos a documentação e redigimos o contrato para o negócio sair sem riscos escondidos.',
    docs: [
      'Matrícula atualizada do imóvel',
      'Documentos de comprador e vendedor',
      'Minuta ou proposta, se já existir'
    ],
    msg: 'Olá! Vim pelo site. Vou fazer um negócio com imóvel e quero um contrato seguro.'
  },
  {
    id: 'despejo',
    label: 'O ocupante não quer sair do imóvel',
    area: 'Despejo e reintegração de posse',
    help: 'Indicamos a medida certa para retomar o imóvel, seja inquilino, ocupante ou invasor.',
    docs: [
      'Contrato de locação, se houver',
      'Comprovantes de atraso ou notificações',
      'Documento que prova que o imóvel é seu'
    ],
    msg: 'Olá! Vim pelo site. O ocupante não quer sair do meu imóvel.'
  },
  {
    id: 'empresa',
    label: 'Tenho uma empresa e preciso de apoio jurídico',
    area: 'Empresarial e Comercial',
    help: 'Organizamos contratos, sociedade e cobranças para a sua empresa crescer com segurança.',
    docs: [
      'Contrato social e CNPJ',
      'Contratos com clientes ou fornecedores',
      'Resumo da situação que preocupa você'
    ],
    msg: 'Olá! Vim pelo site e preciso de apoio jurídico para minha empresa.'
  },
  {
    id: 'trabalho',
    label: 'Tenho uma questão trabalhista',
    area: 'Direito do Trabalho',
    help: 'Analisamos se você tem verbas a receber, como horas extras, FGTS ou indenização por acidente.',
    docs: [
      'Carteira de trabalho',
      'Holerites e termo de rescisão',
      'Conversas e provas do que aconteceu'
    ],
    msg: 'Olá! Vim pelo site e tenho uma questão trabalhista.'
  }
];

let pickedId = 'leilao';

function renderCases() {
  const chipsContainer = document.getElementById('chips');
  if (!chipsContainer) return;

  chipsContainer.innerHTML = '';
  CASES.forEach((item) => {
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = item.id === pickedId ? 'chip is-active' : 'chip';
    btn.textContent = item.label;
    btn.addEventListener('click', () => {
      pickedId = item.id;
      renderCases();
    });
    chipsContainer.appendChild(btn);
  });

  const selected = CASES.find((c) => c.id === pickedId);
  if (!selected) return;

  document.getElementById('sel-area').textContent = selected.area;
  document.getElementById('sel-help').textContent = selected.help;

  const docsContainer = document.getElementById('sel-docs');
  docsContainer.innerHTML = '';
  selected.docs.forEach((doc) => {
    const row = document.createElement('div');
    row.className = 'case__doc-item';
    row.innerHTML = '<span style="color: var(--gold)">—</span><span></span>';
    row.lastChild.textContent = doc;
    docsContainer.appendChild(row);
  });

  const waBtn = document.getElementById('sel-wa');
  const noteInput = document.getElementById('case-note-input');
  const updateWaLink = () => {
    const extra = noteInput && noteInput.value.trim() ? ` (${noteInput.value.trim()})` : '';
    waBtn.href = `https://wa.me/5531995360856?text=${encodeURIComponent(selected.msg + extra)}`;
  };
  updateWaLink();
  if (noteInput && !noteInput.dataset.bound) {
    noteInput.dataset.bound = '1';
    noteInput.addEventListener('input', () => {
      const currentSelected = CASES.find((c) => c.id === pickedId);
      if (!currentSelected) return;
      const extra = noteInput.value.trim() ? ` (${noteInput.value.trim()})` : '';
      waBtn.href = `https://wa.me/5531995360856?text=${encodeURIComponent(currentSelected.msg + extra)}`;
    });
  }
}

function initMobileNav() {
  const toggle = document.getElementById('nav-toggle');
  const nav = document.getElementById('main-nav');
  if (!toggle || !nav) return;

  toggle.addEventListener('click', () => {
    const isOpen = nav.classList.toggle('is-open');
    toggle.setAttribute('aria-expanded', String(isOpen));
  });

  nav.querySelectorAll('a').forEach((link) => {
    link.addEventListener('click', () => {
      nav.classList.remove('is-open');
      toggle.setAttribute('aria-expanded', 'false');
    });
  });
}

function initCarousel() {
  const carousel = document.getElementById('ambientes-carousel');
  if (!carousel) return;

  const track = carousel.querySelector('.carousel__track');
  const slides = Array.from(carousel.querySelectorAll('.carousel__slide'));
  const prevBtn = carousel.querySelector('.carousel__btn--prev');
  const nextBtn = carousel.querySelector('.carousel__btn--next');
  const dotsContainer = carousel.querySelector('.carousel__dots');

  if (!track || slides.length === 0) return;

  let current = 0;
  let timer = null;
  const INTERVAL_MS = 7000;

  const dots = slides.map((_, idx) => {
    const dot = document.createElement('button');
    dot.type = 'button';
    dot.className = idx === 0 ? 'carousel__dot is-active' : 'carousel__dot';
    dot.setAttribute('aria-label', `Ir para foto ${idx + 1}`);
    dot.addEventListener('click', () => {
      goTo(idx);
      resetTimer();
    });
    dotsContainer.appendChild(dot);
    return dot;
  });

  function goTo(index) {
    current = (index + slides.length) % slides.length;
    track.style.transform = `translateX(-${current * 100}%)`;
    dots.forEach((d, i) => d.classList.toggle('is-active', i === current));
  }

  function startTimer() {
    stopTimer();
    timer = setInterval(() => goTo(current + 1), INTERVAL_MS);
  }

  function stopTimer() {
    if (timer) {
      clearInterval(timer);
      timer = null;
    }
  }

  function resetTimer() {
    startTimer();
  }

  if (prevBtn) {
    prevBtn.addEventListener('click', () => {
      goTo(current - 1);
      resetTimer();
    });
  }

  if (nextBtn) {
    nextBtn.addEventListener('click', () => {
      goTo(current + 1);
      resetTimer();
    });
  }

  carousel.addEventListener('mouseenter', stopTimer);
  carousel.addEventListener('mouseleave', startTimer);

  startTimer();
}

document.addEventListener('DOMContentLoaded', () => {
  renderCases();
  initMobileNav();
  initCarousel();
});
