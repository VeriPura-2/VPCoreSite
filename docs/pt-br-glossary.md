# Glossário e regras de redação em português do Brasil (pt-BR)

Cada regra traz, entre parênteses, a regra em inglês que ela reproduz.

## 1. Escopo

- Este arquivo não é publicado. Ele fica fora do deploy (`docs/**` está excluído em `.github/workflows/deploy.yml` e em `deploy.py`).
- Ele é a fonte de verdade para todo o texto em pt-BR do site (páginas em `pt-br/`, `lang.js` e o banner de idioma).
- Em caso de conflito, o `STYLE_GUIDE.md` vence. Depois, corrija este arquivo.
- Thomas, como revisor nativo de pt-BR, revisa e aprova este glossário e as páginas antes do merge.
- O verificador `tests/verify_pt_br.py` lê os blocos marcados da seção 14. Não altere o formato dos marcadores.

## 2. Informação, não decisões

(STYLE_GUIDE, seção 2, regras 1 e 2: "Information, not decisions.")

- A VeriPura nunca aprova, libera ou garante. Use "apontamentos", "revisão", "o que revisar e corrigir".
- Nunca use: aprovado, reprovado, liberado, garantido, assegurado, em conformidade, conforme (como veredito).
- A frase "Sua equipe toma a decisão." aparece na pasta de evidências do herói e no cartão "Quem decide". Os demais exemplos da página levam apenas o rótulo "Exemplo ilustrativo.".
- A linha em inglês "VeriPura never approves or clears a shipment." é traduzida como "A decisão sobre o embarque nunca é da VeriPura.".
- Os botões Pass e Fail do produto são controles do próprio usuário. O texto do site sobre isso permanece como está, sem atribuir o veredito à VeriPura.

## 3. Nomes de marca e produto

(STYLE_GUIDE, seção 1: "Naming and brand.")

Estes nomes ficam sempre em inglês, sem tradução:

- VeriPura™, VeriPura Core™, VeriPura Food™, VeriPura Building Supplies™, VeriPura Cosmetics™, VeriPura Supplements™, VeriPura Pharma™, VeriPura Halal Guardian™
- Consignment Check, Label Validator, Halal Guardian, Smart Ingestion, Compliance Concierge, Consignment Passport, Witness Engine, Lineage, Document Guard
- W3C Verifiable Credentials

Regras:

- A regra do ™ é a mesma do guia em inglês: no cabeçalho, na primeira menção da marca no texto e depois de cada nome de produto ou solução. Em contextos de texto simples (títulos de página, meta descrições), use "VeriPura™" uma vez.
- Gênero: "a VeriPura" (a empresa), "o VeriPura Core" (o produto), "o Core".
- Nomes de pessoas e de empresas não mudam.

## 4. Contagem de agentes

(STYLE_GUIDE, regra 12: "70+ specialist agents.")

- Sempre "70+ agentes especializados". Em toda parte: meta descrições, FAQ, cartões de ferramentas.
- Nunca "50+" nem "até 50".

## 5. Patente

(STYLE_GUIDE, regra 7: exact patent wording.)

- Redação exata: "coberta pelo depósito da VeriPura no USPTO, pedido provisório de patente nos EUA 64/088,697".
- O número fica exatamente como está escrito: 64/088,697.
- Nunca use "protegido" nem "protegida".
- "Patent-pending" vira "Patente pendente".

## 6. Prazos

(STYLE_GUIDE, regra 5: no timelines or durations.)

- Nenhum prazo ou duração sem a aprovação de Thomas.
- Traduza fielmente as frases que já existem em inglês (por exemplo, "em até um dia útil" na mensagem do formulário) e não acrescente nenhuma.

## 7. Pontuação

(STYLE_GUIDE, regra 8: no em dashes; regra 9: sentence case headings.)

- Sem travessão (U+2014) e sem travessão curto (en dash) como substituto. Use vírgulas, pontos ou parênteses.
- Títulos de seção em maiúscula apenas na primeira letra (sentence case). Copie o ponto final exatamente como o elemento em inglês o tem: o h2.title em inglês termina com ".", então o português também termina com ".".
- Aspas: “ ”.
- Frases curtas, voz ativa, substantivos concretos (remessa, certificado, rótulo, arte).

## 8. Números, moeda e datas

(STYLE_GUIDE, regra 10: US$ 600 per day.)

- Moeda: "US$ 600 por dia" (com espaço).
- Na prosa, use o formato brasileiro: 1.200 kg, 0,97.
- Ficam inalterados: códigos SH (por exemplo 0201.30), hashes, horários (13:58), o número da patente e tudo o que está em blocos de código.
- Datas: "17 de outubro de 2026" (dia, "de", mês em minúsculas, "de", ano).
- Data de atualização no aviso de privacidade: "Última atualização: 18 de dezembro de 2026".

## 9. Português do Brasil, não europeu

Use a forma da coluna "Correto". A coluna "Nunca usar" é verificada pelo bloco `ptpt` da seção 14.

| Correto | Nunca usar |
|---|---|
| equipe | equipa |
| arquivo | ficheiro |
| registro | registo |
| contato | contacto |
| fato | facto |
| usuário | utilizador |
| tela | ecrã |
| seção | secção |
| ótimo | óptimo |
| atual | actual |
| direto | directo |
| selecionar | seleccionar |
| anônimo | anónimo |
| econômico | económico |
| celular | telemóvel |
| site | sítio |

Outras regras:

- Use "você". Nunca "tu" nem "vós".
- Use o gerúndio: "estamos verificando", não "a verificar".
- Ortografia do Acordo Ortográfico em vigor no Brasil.

## 10. Tabela de termos (inglês, português, nunca usar)

| Inglês | Português | Nunca usar |
|---|---|---|
| compliance (substantivo de área) | compliance | conformidade como veredito |
| em conformidade, conforme | proibidos como veredito | em conformidade, conforme |
| finding(s) | apontamento(s) | achado(s), resultado(s) como veredito |
| shipment | embarque | |
| consignment | remessa | |
| cargo | carga | |
| lot, batch | lote | |
| bill of lading | conhecimento de embarque (B/L) | |
| commercial invoice | fatura comercial | |
| packing list | romaneio (packing list) | |
| certificate of origin | certificado de origem | |
| health certificate | certificado sanitário | |
| HS code | código SH | |
| customs | aduana | |
| clearance | despacho aduaneiro | liberação |
| importer | importador | |
| forwarder | agente de cargas | |
| supply chain | cadeia de suprimentos | |
| pilot | piloto | |
| co-development pilot | piloto de codesenvolvimento | |
| shadow mode | modo sombra | |
| managed agents | agentes gerenciados | |
| hosted API | API hospedada | |
| orchestrator | orquestrador | |
| specialist agents | agentes especializados | |
| evidence folder | pasta de evidências | |
| tamper-evident record | registro que evidencia adulterações | inviolável, à prova de adulteração |
| anchored on a public blockchain | ancorado em uma blockchain pública | |
| risk score | pontuação de risco | |
| sign-off | assinatura do responsável | aprovação |
| approved establishment list | lista de estabelecimentos habilitados | |
| product approvals | homologações de produto | |
| appropriate safeguards | salvaguardas adequadas | |
| Quality assurance (rota) | Qualidade (QA) | garantia de qualidade |
| industry solution | solução setorial | edição |
| industry (categoria) | setor | |
| Food (rótulo avulso) | Alimentos | |
| Building Supplies (rótulo avulso) | Materiais de construção | |
| Cosmetics (rótulo avulso) | Cosméticos | |
| Supplements (rótulo avulso) | Suplementos | |
| Vitamins and Supplements | Vitaminas e suplementos | |
| Pharma | Farmacêutico | |
| Pharmaceuticals | Produtos farmacêuticos | |

Observações:

- Nomes completos de solução ficam em inglês com ™ (por exemplo "VeriPura Food™", "VeriPura Building Supplies™"). Apenas rótulos de categoria avulsos (rótulos de caixas, nomes de pastas) usam a tabela acima.
- "Live" nunca vira "ao vivo". Veja a seção 11.

## 11. Rótulos e botões fixos

Status:

| Inglês | Português |
|---|---|
| Live | Disponível |
| Under development | Em desenvolvimento |
| Example | Exemplo |
| Illustrative | Ilustrativo |
| Illustrative example. | Exemplo ilustrativo. |

Tags de apontamento:

| Inglês | Português |
|---|---|
| Done | Concluído |
| Matched | Confere |
| Mismatch | Divergência |
| Review | Revisar |
| Not checked | Não verificado |
| Missing | Ausente |
| Checking | Verificando |
| Review: 1 mismatch, 1 flag | Revisar: 1 divergência, 1 alerta |

Ações:

| Inglês | Português |
|---|---|
| Ask about | Perguntar |
| Start a pilot | Iniciar um piloto |
| Talk to us, Contact us | Fale conosco |
| Talk to an engineer | Fale com um engenheiro |
| Book a call | Agende uma conversa |
| Send | Enviar |
| Back to site | Voltar ao site |
| Free trial | Teste grátis (lote B) |
| Discuss a pilot | Conversar sobre um piloto (lote C) |

Navegação:

| Inglês | Português |
|---|---|
| Home | Início |
| Privacy | Privacidade |
| About | Sobre |
| In the media | Na mídia |
| Guides | Guias |
| Industry solutions | Soluções setoriais |
| Work with us | Trabalhe conosco |
| Contact | Contato |

- Formas curtas, se o menu transbordar: "Soluções", "Sobre".
- Textos de JavaScript (modo claro e escuro, menu, carrossel, animação de código, tags de pergunta): exatamente como na tabela da seção 3.4 do plano `.claude/plans/pt-br-site/plan.md`.
  - Modo: "Mudar para o modo claro", "Mudar para o modo escuro".
  - Menu: "Menu", "Fechar".
  - Carrossel: "Verificando", "Ancorado ", "Encaminhado para ", "Exemplo ilustrativo. Sua equipe toma a decisão.", "Pasta de evidências ilustrativa: ", "Setor anterior", "Escolha um setor", "Mostrar ", "Próximo setor", "Pausar", "Reproduzir", "Repetir", "Mostrando ", " (exemplo)", "Disponível", "Exemplo".
  - Core: "Mostrando N de M recursos.", "Requisição", "O Core está verificando", "Resposta", "Resposta recebida", "Perguntar sobre: ", "Conte para que você usaria: ".
- Banner de idioma (em `lang.js`): "Ver esta página em português?", "Ver em português", "Continuar em inglês", rótulo de região "Sugestão de idioma".

## 12. Formulários

- Os rótulos (labels), textos de ajuda e mensagens são traduzidos.
- Cada `<option>` recebe `value` com o texto exato em inglês, por exemplo `<option value="A co-development pilot">Um piloto de codesenvolvimento</option>`. O texto visível é português, o valor enviado continua em inglês.
- O campo `_subject` fica `New enquiry from veripura.com/pt-br` (assunto interno de e-mail, lido pela equipe). Na página do Food: New enquiry from veripura.com/pt-br (Food).
- Campo oculto `language` com o valor `pt-BR` nas páginas em português, e `en` nas páginas em inglês.
- O endpoint do Formspree é o mesmo das páginas em inglês.
- Marcadores `<span class="ph">[...]</span>` do aviso de privacidade ficam em inglês, exatamente como estão.

## 13. Links

- Links para páginas que existem em português (index, core, privacy) permanecem como escritos e passam a resolver dentro de `pt-br/`.
- Links para páginas ainda sem versão em português recebem `../` (por exemplo `../food.html`, `../guides/`).
- Ao publicar uma nova página em português (lotes B, C e D), troque os links `../<página>` das páginas já existentes pelo link relativo à versão em português.
- Links externos não mudam.
- O rodapé `www.veripura.com` aponta para `https://www.veripura.com/pt-br/` (o texto visível não muda).

## 14. Blocos legíveis por máquina

O verificador lê estes dois blocos. Cada linha `- termo` é uma expressão proibida nas páginas em português. Um `*` no final significa "qualquer terminação".

```
<!-- forbidden:start -->
- aprov*
- reprov*
- liberad*
- liberaç*
- liberar*
- libera
- conforme
- conformes
- em conformidade
- garant*
- assegur*
- protegid*
- edição
- ao vivo
- 50+
- até 50
<!-- forbidden:end -->
<!-- ptpt:start -->
- equipa
- ficheiro
- registo
- contacto
- facto
- utilizador
- ecrã
- secção
- óptimo
- actual
- directo
- seleccion*
- anónim*
- económic*
- telemóvel
<!-- ptpt:end -->
```

## 15. Lote B (food, food-estimator e estimador)

Termos adicionados com `pt-br/food.html`, `pt-br/food-estimator.html` e `pt-br/estimator.js`. Todos aguardam a revisão de Thomas.

| Inglês | Português | Observação |
|---|---|---|
| Free trial | Teste grátis | Mantém `href="https://food.veripura.com/"` e o destino do link |
| start the free trial | comece o teste grátis | Frase de apoio no contato |
| Food tools | Ferramentas do Food | Menu e faixa de ferramentas: "Ferramentas do VeriPura Food™" |
| Built on VeriPura Core™ | Construído sobre o VeriPura Core™ | |
| For IT teams | Para equipes de TI | |
| FAQ (menu) | Perguntas | O título da seção é "Perguntas." |
| Cost estimate, Cost estimator | Estimativa de custos, Estimador de custos | |
| Try an example, Clear | Testar um exemplo, Limpar | |
| Net savings, Annual ROI | Economia líquida, ROI anual | "n/a" vira "n/d" |
| Savings (estimate) | Economia estimada | |
| Share of this cost VeriPura Food™ helps you avoid | Parcela deste custo que o VeriPura Food™ ajuda a evitar | "Parcela" no lugar de "share" |
| Your assumption | Sua premissa | |
| Port cost per day | Custo no porto por dia | demurrage e detention ficam em inglês |
| Spoilage and late fees | Perdas e multas por atraso | |
| Rejections, Delays at port | Rejeições, Atrasos no porto | Rejeição de embarque, não "reprovação" |
| Dry goods, Cold chain, Perishable | Cargas secas, Cadeia de frio, Perecível | |
| Industry avg | Média do setor | |
| Hold (customs, sanitary) | Retenção | Igual ao lote A |
| Reefer | Contêiner refrigerado | |
| Loaded cost of an hour | Custo total de uma hora | |
| Illustrative example. Fictional numbers, not customer data. | Exemplo ilustrativo. Números fictícios, não são dados de clientes. | |
| Intake, Mapping, Parse, Trace, Comply, Shield | Entrada, Mapeamento, Leitura, Rastreio, Compliance, Proteção | Nomes das nove etapas (descritivos) |
| Auditor, Findings, Ledger | Auditoria, Apontamentos, Livro-razão | |
| Find, Check, Prove (colunas) | Encontrar, Verificar, Comprovar | |
| Step 1 | Etapa 1 | |
| Pilot, Managed checks | Piloto, Verificações gerenciadas | |
| Start with one consignment | Comece com uma remessa | |
| Role (select) | Sua função | Os valores enviados ficam em inglês |
| Food importer, Food exporter | Importador de alimentos, Exportador de alimentos | |
| Customs broker | Despachante aduaneiro | |
| Carrier | Transportador | |
| Investor | Investidor | |
| freight forwarders, carriers and customs brokers | agentes de cargas, transportadores e despachantes aduaneiros | |
| Import refusal | Recusa de importação | "Rejeição" para rejections da FDA no texto da página |
| tuned for food | ajustado para alimentos | "tuned edition" vira "solução ajustada" (nunca "edição") |

Formato numérico do estimador (`pt-br/estimator.js`): `Intl.NumberFormat('pt-BR')`, por exemplo US$ 25.000, 1.200 e 0,8%. Os códigos de moeda, as taxas e o padrão USD não mudam. O texto enviado no formulário ("Estimativa de custo feita no site...") fica em português. O valor interno `Cost estimate` (campo `asked_about`) fica em inglês.

## 16. Lote C (materiais de construção, cosméticos, suplementos e farmacêuticos)

Termos adicionados com `pt-br/building-supplies.html`, `pt-br/cosmetics.html`, `pt-br/supplements.html` e `pt-br/pharmaceuticals.html`. Todos aguardam a revisão de Thomas. Nomes de órgãos e regimes (FDA, Lacey Act, UFLPA, CBAM, EUDR, CPNP, SCPN, TSCA, EPCIS) mantêm o nome oficial. Não se acrescentam equivalentes brasileiros que não estejam no texto em inglês.

| Inglês | Português | Observação |
|---|---|---|
| Discuss a pilot | Conversar sobre um piloto | Botão, formulário e etiqueta do herói |
| Example. Not yet available. | Exemplo. Ainda não disponível. | |
| Set up on request | Configurado sob demanda | |
| Tuned for building supplies | ajustado para materiais de construção | Mesmo padrão do Food: "ajustado para" |
| GMP | BPF (GMP) na primeira ocorrência da página, depois BPF | "GDP" fica em inglês |
| Manufacturing and distribution practice | Boas práticas de fabricação e de distribuição | |
| mill certificate, mill test certificate | certificado de usina, certificado de ensaio de usina | |
| declaration of performance | declaração de desempenho | |
| antidumping and countervailing duty orders | ordens de direitos antidumping e compensatórios | "duty" em geral: tributos |
| trade remedies | medidas de defesa comercial | |
| forced labor | trabalho forçado | |
| timber legality | legalidade da madeira | |
| carbon border rules | regras de carbono nas fronteiras | |
| landed cost | custo final de chegada | |
| authorised declarant | declarante autorizado | |
| veneer | lâmina | |
| color additive | aditivo corante | |
| skin care | cuidados com a pele | |
| claims (cosmetics, supplements) | alegações | |
| misleading claims | alegações enganosas | |
| cruelty-free | livre de crueldade animal (cruelty-free) | |
| product information file | dossiê de informações do produto | |
| novel food | novo alimento (novel food) | |
| health claim | alegação de saúde | |
| structure and function claims | alegações de estrutura e função | |
| dietary supplement | suplemento dietético | "food supplement": suplemento alimentar |
| certificate of analysis | certificado de análise | |
| qualified person | pessoa qualificada | |
| active ingredient, active substance | princípio ativo, substância ativa | |
| falsified, substandard | falsificado, de qualidade inferior | |
| marketing authorisation | autorização de comercialização | |
| controlled substances | substâncias controladas | |
| serialization | serialização | |
| temperature log | registro de temperatura | |
| written confirmation | confirmação escrita | |
| Quality assurance (rota) | Qualidade (QA) | Igual à seção 10 |
| Origin Check, CBAM Data Check, Lacey Act Declaration Check | Verificação de origem, Verificação de dados do CBAM, Verificação da declaração do Lacey Act | Ferramentas de exemplo (ainda não disponíveis), traduzidas |
| Formula Check, Label and Claims Check, Registration Check | Verificação de fórmula, Verificação de rótulo e alegações, Verificação de registro | Idem |
| Claims Check, Certificate of Analysis Check, Organic certificate checks | Verificação de alegações, Verificação de certificado de análise, Verificação de certificados orgânicos | Idem |
| GMP Certificate Check, Serialization Data Check, Shipment Dossier Check | Verificação de certificado de BPF, Verificação de dados de serialização, Verificação do dossiê do embarque | Idem |
| Stat figures | 20,56%, 1.182, 1º jan. 2026, 50,4 mi, US$ 65 mi, 10,5% | Formato brasileiro nos números em destaque |
| Importer or distributor, Manufacturer, Exporter, Brand or manufacturer | Importador ou distribuidor, Fabricante, Exportador, Marca ou fabricante | Valores enviados ficam em inglês |
| Industry labels in breadcrumbs | Materiais de construção, Cosméticos, Vitaminas e suplementos, Produtos farmacêuticos | Seção 10 |

## 17. Lote D (guias)

Termos adicionados com as 13 páginas de `pt-br/guides/`, já reconciliados (os dois conjuntos de tradutores foram unificados). Todos aguardam a revisão de Thomas. Siglas, nomes de órgãos e regimes (FDA, CBP, APHIS, ACE, PNSI, CHED, TRACES, CPNP, BPJPH, SIHALAL, 19 CFR, 21 CFR, Lacey Act, MoCRA) ficam como no original. Textos exigidos por norma estrangeira (por exemplo o aviso da FDA para suplementos) ficam em inglês, com a tradução entre parênteses.

| Inglês | Português | Observação |
|---|---|---|
| Guides | Guias | Menu, migalhas e rodapé |
| Guides for importers | Guias para importadores | |
| VeriPura Food™ guide (kicker) | Guia do VeriPura Food™ | Idem Cosmetics, Building Supplies, Supplements, Pharma |
| Where VeriPura fits. | Onde a VeriPura entra. | Título da caixa |
| Common questions. | Perguntas frequentes. | Unificado (não "comuns") |
| Sources. | Fontes. | |
| Mismatches to look for. / Mistakes to look for. | Divergências a procurar. / Erros a procurar. | |
| Checks to run before you ship / print / submit | Verificações antes de embarcar / de imprimir / de enviar | Forma curta unificada |
| Last updated: 17 October 2026. | Última atualização: 17 de outubro de 2026. | |
| This guide is information, not legal advice. | Este guia traz informações, não é aconselhamento jurídico. | |
| matches, mismatches, items to review and checks that could not run | itens que conferem, divergências, itens para revisar e verificações que não puderam ser executadas | Caixa "Onde a VeriPura entra" ("itens que conferem", não "o que confere") |
| Your team makes the call. | Sua equipe toma a decisão. | |
| Free trial / Contact us | Teste grátis / Fale conosco | Mesmo destino dos links |
| Check halal artwork | Verificar a arte halal | |
| Built on VeriPura Core™ | Construído sobre o VeriPura Core™ | Igual ao lote C |
| label artwork | arte de rótulo | Singular, unificado |
| registration records | registros | Igual à página de cosméticos |
| Breadcrumb sector names | Alimentos, Cosméticos, Materiais de construção, Vitaminas e suplementos, Produtos farmacêuticos | Início / setor / Guias / título; iguais às páginas de setor |
| cargo declaration | declaração de carga | |
| entry (customs) | declaração de entrada | |
| notify party, consignee, shipper | parte a notificar, consignatário, embarcador | |
| lowest external packaging unit | menor unidade de embalagem externa | |
| general cargo | carga geral | FAK e STC ficam em inglês |
| liquidated damages | indenizações prefixadas (liquidated damages) | |
| post-audit process | processo de pós-auditoria | |
| booking | reserva (booking) | |
| customs broker | despachante aduaneiro | |
| importer of record | importador de registro (importer of record) | Primeira ocorrência de cada guia |
| Entry Summary Declaration (ENS) | Declaração Sumária de Entrada (ENS) | |
| Single Administrative Document | Documento Administrativo Único | |
| Common Health Entry Document (CHED) | Common Health Entry Document (CHED, documento sanitário comum de entrada) | Glosa na primeira ocorrência, em minúsculas |
| border control post | posto de controle fronteiriço | Unificado |
| point of entry | ponto de entrada | |
| free circulation | livre circulação | |
| port health authorities | autoridades sanitárias portuárias | |
| approved (country, establishment) | habilitado(s), com "(approved)" na primeira ocorrência se necessário | "aprovado" é proibido |
| approved establishment | estabelecimento habilitado | |
| approved exporter | exportador autorizado (approved exporter) | |
| FDA does not pre-approve / approve | não emite autorização prévia / autoriza, autorizou | "aprovação" é proibido; não usar "aval" nem "avalizar" |
| batch release | saída de lotes | "liberação" é proibido |
| protected species | espécies com proteção legal | "protegido" é proibido |
| Halal Product Assurance (Law No. 33 of 2014) | Halal Product Assurance | Nome oficial mantido: "garantia" é proibido |
| quota goods | mercadorias sujeitas a cotas | |
| proof of origin | comprovação de origem | Unificado (não "prova de origem") |
| invoice declaration, REX statement | declaração na fatura, declaração REX | |
| chamber of commerce | câmara de comércio | |
| commodity code | código de mercadoria (commodity code) | Reino Unido |
| Binding Tariff Information (BTI) | Informação Tarifária Vinculante (BTI) | |
| Binding Origin Information | Informação de Origem Vinculante | |
| binding ruling | decisão vinculante (binding ruling) | |
| Advance Tariff Ruling | Advance Tariff Ruling (decisão tarifária antecipada) | |
| VAT (UK) | VAT (imposto sobre valor agregado do Reino Unido) | Glosa na primeira ocorrência |
| food business operator | operador da empresa alimentar | |
| prepacked food | alimento pré-embalado | |
| mandatory particulars | menções obrigatórias | |
| date of minimum durability ("best before") | data de durabilidade mínima ("consumir de preferência antes de") | |
| "use by" date | data-limite de consumo ("use by") | |
| nuts (EU Annex II) | castanhas e nozes (frutos de casca rija) | Termo brasileiro, com o termo da versão portuguesa do regulamento entre parênteses na primeira ocorrência |
| sesame seeds (EU Annex II) | sementes de gergelim (sésamo) | Igual ao guia dos EUA |
| tree nuts, crustacean shellfish (US) | castanhas e nozes (tree nuts), crustáceos | |
| raw produce | hortifrútis crus | |
| x-height | altura do x | |
| same field of vision | mesmo campo visual | |
| principal display panel, information panel | painel principal de exibição, painel de informações | |
| statement of identity | declaração de identidade | |
| net quantity of contents | conteúdo líquido | |
| country of origin marking | indicação do país de origem | |
| additional 10 percent duty | tributo adicional de 10% | |
| responsible person | pessoa responsável | |
| product information file | dossiê de informações do produto | Igual ao lote C |
| safety substantiation | comprovação de segurança | |
| facility registration, product listing | registro de instalações, listagem do produto | |
| serious adverse event reports | relatórios de eventos adversos graves | |
| fragrance allergen labeling | rotulagem de alérgenos de fragrância | |
| Prior Notice, PN Confirmation Number | Prior Notice, PN Confirmation Number | Nomes oficiais em inglês ("o Prior Notice") |
| refusal of admission | recusa de admissão | |
| mutual recognition arrangement | acordo de reconhecimento mútuo | |
| foreign halal certificate | certificado halal estrangeiro | |
| non-halal statement | declaração de que não é halal ("non-halal") | |
| disclaimer (code, ACE) | código de disclaimer (isenção de declaração) | |
| country of harvest | país de extração | Madeira |
| board feet | pés-tábua (board feet) | |
| Member State | Estado-Membro | |
| Union database | banco de dados da União | |
| Directive 2001/83/EC, 2002/46/EC | Diretiva 2001/83/CE, 2002/46/CE | |
| Regulation (EU) No / (EC) No | Regulamento (UE) nº / (CE) nº | "nº" (Brasil), nunca "n.º" |
| qualified person | pessoa qualificada | Igual ao lote C |
| safety features | dispositivos de segurança | |
| salvager | recuperador (salvager) | 21 CFR 207 |
| strength, dosage form | concentração, forma farmacêutica | |
| US agent | agente nos EUA | |
| proprietary blend | mistura proprietária (proprietary blend) | |
| structure and function statement | declaração de estrutura e função | |
| FDA required disclaimer (supplements) | texto exigido, mantido em inglês, com tradução entre parênteses | Texto de rótulo |
