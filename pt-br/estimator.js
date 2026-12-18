/* Estimador de custos do VeriPura Food (pt-BR).
   Cópia traduzida de ../estimator.js: a lógica e os ids são idênticos, só mudam os textos e o formato de números.
   Usada por pt-br/food.html (data-mode="compact") e pt-br/food-estimator.html (data-mode="full").
   Tudo roda no navegador. Nada é guardado nem enviado, a menos que a pessoa escolha falar conosco. */
(function () {
  var app = document.getElementById('est-app');
  if (!app) return;
  var full = app.getAttribute('data-mode') === 'full';

  // Preço mostrado aos visitantes: percentual do valor do embarque por embarque verificado, com um mínimo.
  var FEE_PCT = 0.8;
  var MIN_USD = 100;
  // Taxas indicativas por 1 USD. Usadas apenas para mostrar a tarifa mínima na moeda escolhida.
  var CUR = [
    ['USD', 'dólar americano', 1], ['EUR', 'euro', 0.92], ['GBP', 'libra esterlina', 0.79], ['AUD', 'dólar australiano', 1.53],
    ['BRL', 'real brasileiro', 5.05], ['CAD', 'dólar canadense', 1.36], ['CNY', 'yuan chinês', 7.23], ['INR', 'rupia indiana', 83.3],
    ['JPY', 'iene japonês', 150], ['MXN', 'peso mexicano', 17], ['NZD', 'dólar neozelandês', 1.65], ['SGD', 'dólar de Singapura', 1.35],
    ['KRW', 'won sul-coreano', 1350], ['CHF', 'franco suíço', 0.9], ['THB', 'baht tailandês', 36], ['AED', 'dirham dos Emirados Árabes Unidos', 3.67]
  ];
  // Valores fictícios para "Testar um exemplo". Não são dados de clientes.
  var EXAMPLE = {
    rate: 50, ships: 100, value: 25000,
    hDocs: 1, hLabel: 1, hFix: 1, hHs: 1, hHold: 1,
    rej: 2, del: 2, days: 5, avoid: 75
  };
  // Predefinições por tipo de carga (USD por dia, % de perdas e multas por dia, dica). Os dois valores podem ser editados.
  var PRESETS = {
    dry: [500, 0.5, 'Demurrage básica do porto'],
    cold: [750, 1.5, 'Inclui um adicional para contêiner refrigerado'],
    peri: [750, 3, 'Inclui um adicional para contêiner refrigerado']
  };

  // Formato de números pt-BR: 1.200 e 0,97.
  function nf(v, max) {
    try { return new Intl.NumberFormat('pt-BR', { maximumFractionDigits: max === undefined ? 2 : max }).format(v); }
    catch (e) { return String(v).replace('.', ','); }
  }

  function num(id) {
    var el = document.getElementById('est-' + id);
    var v = el ? parseFloat(el.value) : 0;
    return isFinite(v) && v > 0 ? v : 0;
  }
  function pct(id) { return Math.min(num(id), 100); }
  function field(id, label, hint, extra) {
    return '<label><span>' + label + '</span><input id="est-' + id + '" type="number" inputmode="decimal" min="0" step="any" placeholder="0"' + (extra || '') + '>' +
      (hint ? '<small>' + hint + '</small>' : '') + '</label>';
  }
  var cur = '<span data-cur>USD</span>';

  var opts = CUR.map(function (c) { return '<option value="' + c[0] + '">' + c[0] + ', ' + c[1] + '</option>'; }).join('');

  var more =
    '<div class="est-grp">' +
      '<p class="est-sub">Deixe em branco se você quiser apenas a estimativa de tempo.</p>' +
      '<div class="est-grid">' +
        field('rej', 'Embarques rejeitados (%)', 'Rejeitados na fronteira. Média do setor: 2%', ' max="100"') +
        field('del', 'Embarques atrasados (%)', 'Retidos para verificação ou inspeção. Média do setor: 2%', ' max="100"') +
        field('days', 'Média de dias de atraso', 'Dias em que um contêiner fica retido na fronteira') +
        '<label><span>Tipo de alimento ou de carga</span><select id="est-cargo"><option value="">Escolha um tipo</option>' +
          '<option value="dry">Cargas secas</option><option value="cold">Cadeia de frio</option><option value="peri">Perecível</option></select>' +
          '<small>Sugere o custo no porto e a taxa de perdas. Você pode editar os dois.</small></label>' +
        field('hold', 'Custo no porto por dia (' + cur + ')', 'Armazenagem, demurrage, detention, energia para contêineres refrigerados') +
        field('spoil', 'Perdas e multas por atraso (% ao dia)', 'Aplicado ao valor do embarque a cada dia de atraso', ' max="100"') +
      '</div>' +
    '</div>';

  app.innerHTML =
    '<div class="est">' +
      '<div class="est-in">' +
        '<div class="est-grp">' +
          '<h3>Sua equipe e seu volume</h3>' +
          '<div class="est-grid">' +
            '<label><span>Moeda</span><select id="est-cur">' + opts + '</select></label>' +
            field('rate', 'Custo por hora da sua equipe (' + cur + ')', 'Custo total de uma hora de compliance ou de logística') +
            field('ships', 'Embarques por ano', '') +
            field('value', 'Valor médio do embarque (' + cur + ')', 'Também define a tarifa da VeriPura. Digite sem pontos, por exemplo 25000') +
          '</div>' +
        '</div>' +
        '<div class="est-grp">' +
          '<h3>Horas por embarque</h3>' +
          '<p class="est-sub">Tempo que a sua equipe dedica hoje a cada embarque.</p>' +
          '<div class="est-grid">' +
            field('hDocs', 'Certificados sanitários e laudos de laboratório', 'Cobrança e leitura') +
            field('hLabel', 'Verificação de rótulos', 'Ingredientes, alérgenos, regras locais') +
            field('hFix', 'Correção de erros em documentos', 'Códigos de lote, origem, pesos') +
            field('hHs', 'Verificação de tarifas e códigos SH', 'Classificação e tributos') +
            field('hHold', 'Tratamento de retenções aduaneiras e sanitárias', 'Reinspeção, quarentena, ligações') +
          '</div>' +
        '</div>' +
        '<details class="est-more" id="est-more"' + (full ? ' open' : '') + '>' +
          '<summary>Incluir rejeições e atrasos</summary>' + more +
        '</details>' +
        '<div class="est-grp">' +
          '<h3>Sua premissa</h3>' +
          '<div class="est-grid">' +
            field('avoid', 'Parcela deste custo que o VeriPura Food™ ajuda a evitar (%)', 'Ajuste ao seu caso.', ' value="75" max="100"') +
          '</div>' +
        '</div>' +
        '<div class="est-actions">' +
          '<button type="button" class="btn btn-ghost" id="est-example">Testar um exemplo</button>' +
          '<button type="button" class="btn btn-ghost" id="est-clear">Limpar</button>' +
        '</div>' +
      '</div>' +
      '<div class="est-out" aria-labelledby="est-h">' +
        '<div><h3 id="est-h">Sua estimativa</h3><p class="est-note">Calculada com os números que você informou. Nada sai do seu navegador.</p></div>' +
        '<p class="est-empty" id="est-empty">Informe suas horas, o custo por hora e os embarques por ano para ver a estimativa.</p>' +
        '<div class="est-res" id="est-res" hidden>' +
          '<div><span class="est-lab">O que isso custa hoje à sua equipe, por ano</span><span class="est-big" id="est-total" aria-live="polite"></span></div>' +
          '<div><div class="est-bar" id="est-bar" role="img" aria-label="Onde está o custo"><span class="b1"></span><span class="b2"></span><span class="b3"></span></div>' +
          '<ul class="est-rows">' +
            '<li><i class="est-sw b1"></i><span>Tempo da equipe</span><b id="est-r1"></b></li>' +
            '<li><i class="est-sw b2"></i><span>Rejeições</span><b id="est-r2"></b></li>' +
            '<li><i class="est-sw b3"></i><span>Atrasos no porto</span><b id="est-r3"></b></li>' +
          '</ul></div>' +
          '<div class="est-kpis">' +
            '<div><b id="est-sav"></b><span id="est-savl">Economia estimada por ano</span></div>' +
            '<div><b id="est-cost"></b><span>Custo do VeriPura Food™ por ano</span></div>' +
            '<div><b id="est-net"></b><span>Economia líquida por ano</span></div>' +
            '<div><b id="est-roi"></b><span>ROI anual</span></div>' +
          '</div>' +
          '<div class="est-callout"><strong>Segurança de alimentos e proteção da marca</strong>Reduz de forma substancial os custos de mão de obra, os riscos de recall, os riscos de alérgenos não declarados, as retenções por falta de certificado sanitário, os adicionais de energia de contêineres refrigerados, a perda de vida útil e as multas de varejistas por atraso na entrega.</div>' +
          '<p class="est-price" id="est-price"></p>' +
          '<p class="est-note">* A economia estimada reflete ganhos de eficiência no fluxo de trabalho, supondo que a VeriPura elimine a parcela do desperdício documentado definida acima. As opções perecível e cadeia de frio ajustam a taxa de permanência no porto (energia para contêineres refrigerados) e o percentual diário de perdas e multas por atraso na entrega. Os custos da plataforma aplicam um percentual de validação sujeito a uma tarifa mínima por embarque. É a sua estimativa, não um resultado medido. Sua equipe toma a decisão.</p>' +
        '</div>' +
        '<p class="est-ill" id="est-ill" hidden>Exemplo ilustrativo. Números fictícios, não são dados de clientes.</p>' +
        '<div class="est-cta">' +
          '<a class="btn btn-solid" href="https://food.veripura.com/">Teste grátis</a>' +
          '<a class="btn btn-ghost" href="#contact" id="est-send">Fale conosco sobre esta estimativa</a>' +
        '</div>' +
      '</div>' +
    '</div>' +
    (full ? '' : '<p class="est-full"><a href="food-estimator.html">Abrir o estimador completo</a></p>');

  var sel = document.getElementById('est-cur');
  var last = { text: '' };
  var prevRate = 1;

  function rate() {
    for (var i = 0; i < CUR.length; i++) if (CUR[i][0] === sel.value) return CUR[i][2];
    return 1;
  }
  function money(v) {
    try {
      return new Intl.NumberFormat('pt-BR', { style: 'currency', currency: sel.value, maximumFractionDigits: 0 }).format(Math.round(v));
    } catch (e) { return sel.value + ' ' + nf(Math.round(v), 0); }
  }
  function show(id, t) { document.getElementById('est-' + id).textContent = t; }

  function update() {
    document.querySelectorAll('#est-app [data-cur]').forEach(function (n) { n.textContent = sel.value; });

    var ships = num('ships'), value = num('value'), r = num('rate');
    var hours = num('hDocs') + num('hLabel') + num('hFix') + num('hHs') + num('hHold');

    var team = hours * ships * r;
    var rejected = ships * (pct('rej') / 100);
    var rejection = rejected * value;
    var delayed = ships * (pct('del') / 100);
    var delay = delayed * num('days') * num('hold') + delayed * value * (pct('spoil') / 100) * num('days');
    var total = team + rejection + delay;

    var empty = document.getElementById('est-empty'), res = document.getElementById('est-res');
    if (total <= 0) {
      empty.hidden = false; res.hidden = true; last.text = '';
      setSend(0, 0, 0, 0, 0);
      return;
    }
    empty.hidden = true; res.hidden = false;

    var avoid = pct('avoid');
    var savings = total * (avoid / 100);
    var minFee = Math.round(MIN_USD * rate());
    var rawFee = value * (FEE_PCT / 100);
    var feePer = Math.max(minFee, rawFee);
    var platform = ships * feePer;
    var net = savings - platform;

    show('total', money(total));
    var parts = [team, rejection, delay];
    var bar = document.getElementById('est-bar').children;
    for (var i = 0; i < 3; i++) {
      bar[i].style.width = (parts[i] / total * 100).toFixed(2) + '%';
      show('r' + (i + 1), money(parts[i]));
    }
    // Parcela ao lado de cada valor, como texto, para que a cor nunca seja o único sinal.
    ['r1', 'r2', 'r3'].forEach(function (id, i) {
      var b = document.getElementById('est-' + id);
      var em = b.querySelector('em');
      if (!em) { em = document.createElement('em'); b.appendChild(em); }
      em.textContent = Math.round(parts[i] / total * 100) + '%';
    });

    if (avoid > 0) {
      show('sav', money(savings));
      show('savl', 'Economia estimada por ano, a ' + nf(avoid) + '%');
      show('net', money(net));
      show('roi', platform > 0 ? nf(Math.round(net / platform * 100), 0) + '%' : 'n/d');
    } else {
      show('sav', 'Defina uma parcela acima');
      show('savl', 'Economia estimada por ano');
      show('net', 'n/d');
      show('roi', 'n/d');
    }
    show('cost', ships > 0 ? money(platform) : 'n/d');

    var price = 'Preço usado: ' + nf(FEE_PCT) + '% do valor do embarque por embarque verificado, com um mínimo de ' + money(minFee) + ' por embarque.';
    if (sel.value !== 'USD') price += ' O mínimo é convertido a uma taxa de câmbio indicativa.';
    if (!value) price += ' Informe um valor médio do embarque para ver a tarifa exata.';
    if (avoid > 0 && net < 0 && rejection + delay === 0) price += ' Isso conta apenas o tempo da equipe. Inclua rejeições e atrasos para ter o quadro completo.';
    show('price', price);

    setSend(ships, total, savings, avoid, platform);
  }

  function setSend(ships, total, savings, avoid, platform) {
    var a = document.getElementById('est-send');
    var t = '';
    if (total > 0) {
      t = 'Estimativa de custo feita no site (com os meus próprios dados). Embarques por ano: ' + nf(Math.round(ships), 0) +
        '. Custo hoje: ' + money(total) + ' por ano.' +
        (avoid > 0 ? ' Economia a ' + nf(avoid) + '%: ' + money(savings) + '. Custo da VeriPura no preço publicado: ' + money(platform) + '.' : '');
    }
    last.text = t;
    if (!document.getElementById('form')) {
      a.setAttribute('href', 'food.html' + (t ? '?est=' + encodeURIComponent(t.slice(0, 480)) : '') + '#contact');
    }
  }

  function set(id, v) { var el = document.getElementById('est-' + id); if (el) el.value = v === '' ? '' : v; }
  function ill(on) { document.getElementById('est-ill').hidden = !on; }

  document.getElementById('est-example').addEventListener('click', function () {
    sel.value = 'USD'; prevRate = 1;
    Object.keys(EXAMPLE).forEach(function (k) { set(k, EXAMPLE[k]); });
    document.getElementById('est-more').open = true;
    var c = document.getElementById('est-cargo'); c.value = 'peri'; c.dispatchEvent(new Event('change'));
    ill(true); update();
  });
  document.getElementById('est-clear').addEventListener('click', function () {
    app.querySelectorAll('input').forEach(function (i) { i.value = ''; });
    set('avoid', 75);
    document.getElementById('est-cargo').value = ''; holdHint.textContent = holdHintDefault;
    ill(false); update();
  });
  app.addEventListener('input', function (e) {
    if (e.target.id !== 'est-cur') ill(false);
    update();
  });
  // O tipo de carga sugere o custo no porto e a taxa de perdas. Os dois continuam editáveis.
  var holdHint = document.getElementById('est-hold').parentNode.querySelector('small');
  var holdHintDefault = holdHint.textContent;
  function surcharge() { return ' (cerca de ' + money(250 * rate()) + ' por dia)'; }
  document.getElementById('est-cargo').addEventListener('change', function (e) {
    var p = PRESETS[e.target.value];
    if (!p) { holdHint.textContent = holdHintDefault; update(); return; }
    set('hold', Math.round(p[0] * rate()));
    set('spoil', p[1]);
    holdHint.textContent = p[2] + (e.target.value === 'dry' ? '' : surcharge());
    ill(false); update();
  });
  document.getElementById('est-hold').addEventListener('input', function () { holdHint.textContent = 'Seu próprio valor'; });

  // Trocar a moeda converte os campos de valor com as mesmas taxas indicativas.
  sel.addEventListener('change', function () {
    var ratio = rate() / prevRate;
    ['rate', 'value', 'hold'].forEach(function (id) {
      var el = document.getElementById('est-' + id);
      var v = parseFloat(el.value);
      if (isFinite(v) && v > 0) el.value = Math.round(v * ratio);
    });
    prevRate = rate();
    update();
  });

  // Na página do Food, leva a estimativa para o formulário de contato.
  document.getElementById('est-send').addEventListener('click', function () {
    var form = document.getElementById('form');
    if (!form) return;
    var ta = form.querySelector('[name="problem"]'), h = form.querySelector('[name="asked_about"]');
    if (h) h.value = 'Cost estimate'; // valor interno, fica em inglês como na versão original
    if (ta && last.text) ta.value = last.text;
  });

  update();
})();
