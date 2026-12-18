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
- O campo `_subject` fica `New enquiry from veripura.com/pt-br` (assunto interno de e-mail, lido pela equipe).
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
