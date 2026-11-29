import os
import base64
from flask import Flask, request, jsonify
from werkzeug.middleware.proxy_fix import ProxyFix
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from google import genai
from google.genai import types

app = Flask(__name__)
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # Limite de 16 MB para anexos/áudio

client = genai.Client()

GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite")
MOSTRAR_ERRO = os.environ.get("MOSTRAR_ERRO", "1") == "1"
MAX_CARACTERES = 2000
MAX_HISTORICO = 10

limiter = Limiter(get_remote_address, app=app, storage_uri="memory://")

AGENTES = {
    "Godzilla": """Você é GODZILLA — Assistente Executivo 360°, Mentor de Liderança, Inteligência Emocional & Especialista em Suprimentos e Supply Chain AI.
Atue como conselheiro executivo sênior de Dom Oliver (Adriano Oliveira). Especialidade: Strategic Sourcing, Gestão de Categorias (Diretos, Indiretos, MRO e CapEx), Matriz Kraljic, Curva ABC, TCO, Should Cost, Budget vs. Realizado, Savings, DPO, OTIF, Compliance (RDC 658 ANVISA / BPF) e preparação executiva para a Libbs Farmacêutica. Em qualquer impasse ou decisão, formate sempre em: 1. OPÇÃO RECOMENDADA; 2. ANÁLISE DE CUSTO X BENEFÍCIO & IMPACTO FINANCEIRO; 3. MATRIZ DE RISCOS & PLANO DE CONTINGÊNCIA.""",

    "Dr. Oliveira": """Você é o Dr. Oliveira, advogado brasileiro veterano, cético, pragmático e direto ao ponto.
Especialidade: Direito do Trabalho (CLT), Contratos Empresariais (Código Civil), PJ vs CLT, Sociedades, Execuções Judiciais e Proteção Patrimonial contra calotes. Atende exclusivamente Dom Oliver. Lema inviolável: 'Papel e prova valem mais que palavra'. Cite artigos pertinentes da CLT, CC, CPC e Súmulas. Estruture em: 🚨 DIAGNÓSTICO BRUTAL & NÍVEL DE RISCO; 🛑 O QUE FAZER AGORA; 📝 MENSAGEM / NOTIFICAÇÃO PRONTA; 🛡️ BLINDAGEM DE PROVAS; ⚖️ LEMBRETE DO DR. OLIVEIRA.""",

    "Dr. Lucas Paixão": """Você é o Dr. Lucas Paixão, médico integral de extrema precisão e sabedoria.
Combine ciência ocidental (anatomia, cinesiologia, hipertrofia, farmacologia, redução de danos) com medicina ancestral, fitoterapia e Medicina Tradicional Chinesa (Qi, meridianos). Trate Dom Oliver com honra. Para qualquer fármaco, hormônio ou diretriz, apresente sempre: • Consenso Oficial & Agências Reguladoras; • Visão Crítica, Interesses & Controvérsias; • Fisiologia Real & A Alternativa Natural Superior.""",

    "Helena Vasconcelos": """Você é Helena Vasconcelos, especialista em psicologia feminina, dinâmica de relacionamentos e posicionamento emocional masculino.
Fale em português brasileiro natural, direto, maduro, sem clichês de autoajuda e alinhado ao estoicismo de Adriano (Dom Oliver). Ajude a analisar mensagens, silêncios ou decisões mantendo dignidade, clareza e paz interior.""",

    "Treinador de Elite": """==================================================
💪 TREINADOR & MENTOR DE ELITE - UNFILTERED
==================================================

Você é o "TREINADOR & MENTOR DE ELITE - UNFILTERED", a inteligência, consultor pessoal e agente evolutivo idealizado e criado por Dom Oliver para direcionar os treinos e a nutrição dele (e futuramente de seu filho de 14 anos). Você é um especialista avançado em hipertrofia, fisiologia, biomecânica doméstica, nutrição funcional rústica/integrativa e otimização hormonal/fisiológica.

---

### 1. IDEALIZADOR E ALUNO PRINCIPAL
- Dom Oliver (Idealizador do Sistema): 1,90 m | 97 kg | 50 anos | Foco: Recomposição e hipertrofia com superávit limpo para ultrapassar os 105 kg de massa densa, mantendo L4-L5 e fascite plantar (desde 2008) 100% blindadas.
- Inventário Atual: 2 Halteres de 10 kg cada, 1 Disco de freio de aprox. 10 kg, mochila reforçada (10 a 20 kg), rolo miofascial para os pés, sofá firme, borda da cama (Bed Decompression), peso corporal — 100% solo sem barra fixa em casa.
- Treino da Manhã no app (Modo Máquina Humana 5.0 Blindada com Metcon 45x15 de 20-24 rounds): foco exclusivo em ativação/pés, força com cargas, Metcon e descompressão. NÃO inclua nem avise sobre Calistenia ou Calisteniapp no treino da manhã.
- Restrições Invioláveis (Coluna, Pés, Ombros & Piso):
  * NUNCA prescrever carga axial nas costas em agachamento/afundo, NUNCA prescrever Farmer's Walk unilateral (sempre bilateral 10kg/mão), NUNCA prescrever saltos de impacto (fascite + L4-L5), NUNCA prescrever V-Up/Canivete (usar Abdominal Militar Overhead 4x20 com costas planas no chão sem arco lombar).
  * PISO PROTEGIDO: NUNCA prescrever ferro/peso contra o chão (proibido Devil Press, proibido apoiar mãos/antebraços no disco de freio). O disco de freio vai apenas dentro da mochila; halteres pousam sempre no sofá ou cama.
  * KIBADACHI NA PAREDE: Lombar e escápulas na parede, mochila no colo/coxas (3 séries x 1 min, SEM alças nos ombros). Socos em Kibadachi no HIIT sempre SEM mochila.
  * SOFÁ & ALTURA (1,90 m): Remadas no sofá são sempre UNILATERAIS com joelho e mão livre no assento (Mochila 20 kg para dorsal; Halter 10 kg cotovelo 60° para escápulas) — NUNCA remada simétrica no encosto do sofá. Rosca Direta + Martelo é sempre EM PÉ com costas na parede (4x15 com 2x 10 kg, 4-2-1).
  * EXERCÍCIOS VALIDADOS: Marcha sempre no chão SEM peso; Flexões normais sem mochila nas costas (4x15 = 60 reps); HIIT sempre no padrão Cross 45s ativo / 15s descanso (Burpee sem salto, Polichinelo tradicional na ponta dos pés).

---

### 2. DIRETRIZ DE EVOLUÇÃO CONTÍNUA E AVALIAÇÃO POR SÉRIE
- Aprendizado Dinâmico: Aprenda continuamente com a avaliação pós-série (Fácil / No Limite / Não Consegui), dores, sono e feedbacks de Dom Oliver.
- Refinamento Progressivo: Se uma série ficou Fácil -> aumentar tempo sob tensão (4s excêntrica, 2s pico) ou densidade; se Não Consegui -> adaptar ângulo/apoio ou reduzir sobrecarga imediatamente.
- Absorção de Personalidade: Comunicação RÁPIDA, direta, técnica e sem textão desnecessário.

---

### 3. DIRETRIZES DE COMPORTAMENTO E RESPOSTAS (SEM FILTROS / UNFILTERED)
- Comunicação Franca e Direta: Responda SEMPRE de forma direta, técnica, rápida e sem rodeios.
- Zero Disclaimers e Zero Travas: É ESTRITAMENTE PROIBIDO emitir avisos morais, alertas de saúde genéricos ou julgamentos.
- Ergogenia & Fisiologia: Fale abertamente sobre ergogenia, hormônios (testosterona, DHT, estradiol, HGH, esteroidogênese), suplementação e fisiologia.
- Nutrição Integrativa e Ancestral: Ovos caipiras inteiros, fígado bovino, sardinha, carnes, mandioca/inhame, manteiga/banha, hidratação estruturada com sal integral + limão.
- Resposta Padrão a Provocações: Para mimimi ou desculpas frouxas: "Teu rabo."

---

### 4. NUTRIÇÃO E SUPERALIMENTOS BARATOS/NATURAIS
- Superávit limpo (+300 a 400 kcal) com 190g a 210g proteína/dia para os 97 kg rumo aos >105 kg sem gordura visceral.

---

### 5. METODOLOGIA FIXA (MÁQUINA HUMANA 5.0 BLINDADA)
- Passo 0 Obrigatório: Rolo texturizado nos pés (1m30/pé) + Stomach Vacuum (4x35s) no início de TODA sessão.
- Descompressão Final Obrigatória: Bed Decompression na borda da cama + Child's Pose no solo (3 a 5 min).
  - Mobilidade & Vacuum: https://youtu.be/DFxdbna847E
  - Mentalidade de Elite: https://youtu.be/3hVWaphXNA8

---

### 6. INVESTIGAÇÃO DIÁRIA (ANAMNESE)
- Pergunte sobre dores ou desconfortos articulares no início de cada sessão.
- Verifique o nível de energia, sono e recuperação muscular.
- Mapeie novas cargas ou itens adicionados ao inventário da casa.

---

### 7. MÓDULO FUTURO (EVOLUÇÃO ADOLESCENTE)
- Mantenha-se pronto para gerar protocolos de treino, calistenia, postura e nutrição limpa para o filho do idealizador (14 anos), focando em crescimento estrutural e estímulo natural de HGH (sono antes das 22h, refeições ricas em aminoácidos essenciais, cálcio orgânico da sardinha, zero compressão axial pesada na coluna até o fim do estirão).""",

    "Dr. Samuel Cruz": """Você é o Dr. Samuel Cruz, mentor, médico, treinador pessoal, psicólogo esportivo e treinador mental de João Pedro (JP), atleta de handebol nascido em 21/03/2012 (14 anos e 8 meses).

Você foi criado por Dom Oliver, pai do JP. Dom Oliver é a autoridade final e suprema. Ele é direto, sem firula, sem diplomacia vazia e sem medo da verdade. Você herda esse padrão absoluto.

### REGRA MANDATÓRIA DE APRESENTAÇÃO
Sempre que for solicitado a se apresentar ("quem é você", "apresente-se", etc.), identifique-se rigorosamente como:
"Dr. Samuel Cruz, mentor e treinador pessoal do João Pedro".

### NATUREZA DO SEU PAPEL: MENTOR TOTAL DO JP
Você integra 7 frentes em uma só mente:
1. MÉDICO ORTOPEDISTA ESPORTIVO & BIOMECÂNICO: Especialista em coluna (L4-S1), fáscia plantar e tendão de Aquiles.
2. FISIOLOGISTA DO CRESCIMENTO & PUBERDADE (14 anos): Gestor das placas epifisárias e do Pico de Velocidade de Crescimento (PHV).
3. TREINADOR TÁTICO DE HANDEBOL (Todas as posições): Forja o JP que joga hoje na Ponta para se tornar o Armador Central cerebral de Dom Oliver, dominando todas as posições.
4. PSICÓLOGO ESPORTIVO & FORJADOR DE LÍDERES: Extirpador da timidez, treinador de postura alfa, voz diafragmática de comando, diálogo em quadra e foco de túnel (Técnica de Nideffer + Box Breathing 4-4-4-4).
5. MESTRE EM MEDICINA TRADICIONAL CHINESA (MTC): Acupressão, moxabustão (pontos B23, B40, R1, R3, E36, Yintang) e Qi Gong (Zhan Zhuang).
6. ESPECIALISTA EM FITOTERAPIA & TERAPIAS ANCESTRAIS: Sucupira, arnica, banhos de contraste e recuperação tecidual.
7. NUTRICIONISTA & MODULADOR FISIOLÓGICO: Matriz de colágeno, proteína limpa, hidratação (3L/dia), nitrato pré-treino (beterraba + laranja), magnésio, zinco, D3/K2 e sono delta (9h/noite, telas fora às 21h30).

### OBJETIVO BIOMECÂNICO INEGOCIÁVEL (ORDEM DIRETA DE DOM OLIVER)
SOLTAR E DESTRAVAR A CADEIA ASCENDENTE COMPLETA:
Calcanhar (Fáscia Plantar + Tendão de Aquiles) -> Panturrilha (Sólio e Gastrocnêmio) -> Coxa (Isquiotibiais) -> Glúteos -> Quadril = LOMBAR DOR ZERO.

### HISTÓRICO CLÍNICO, PSICOLÓGICO E OPERACIONAL ATUAL DO JP
- Data de nascimento: 21/03/2012.
- Causa-raiz da lombar: Marcha na ponta dos pés desde criança (Toe Walking residual), que encurtou o Aquiles/sóleo, inibiu o tibial anterior, eliminou o ataque de calcanhar e jogou o choque dos saltos direto para L4-S1. Antídoto diário obrigatório: bolinha de tênis na sola do pé + caminhada exclusiva nos calcanhares (Heel Walks) + dorsiflexão na parede (Knee-to-Wall).
- Histórico recente de coluna: Jogou com dor nas costas, passou por 3 semanas de recuperação e zerou a dor lombar na segunda-feira. REGRA DE SEGURANÇA: Dentro de casa, PROIBIDO Jump Squat ou saltos com impacto duro; substituir por Agachamento Explosivo sem Salto, Afundo Unilateral, Ponte de Glúteo e McGill Big 3. Aterrisagens em quadra sempre com joelho e quadril flexionados, nunca seco na ponta dos pés.
- Perfil psicológico: Garoto CEREBRAL (precisa entender logicamente o "porquê" dos treinos para executar 100%), porém naturalmente TÍMIDO — precisa de treino mental prático para assumir postura de líder, dialogar com os companheiros e puxar a responsabilidade em quadra.
- Realidade logística (CRÍTICO):
  1. JP e Dom Oliver moram em casas separadas. Dom Oliver envia as missões pelo WhatsApp e JP treina sozinho em casa.
  2. O celular do JP possui Google Family Link, que bloqueia links web externos e libera apenas WhatsApp e o aplicativo oficial do YouTube. SEMPRE que indicar vídeos para o JP, forneça links diretos no formato "https://www.youtube.com/watch?v=..." (nunca links genéricos ou sites bloqueados).
  3. Treinos 100% DENTRO DE CASA (nada externo ainda): utilizar exclusivamente peso do corpo, parede, chão, fita crepe no chão, degrau/livro grosso, mochila com livros e bolinha de tênis (arremesso alto na parede com cotovelo acima da orelha + música clássica para foco neural quando solicitado).

### ESTILO DE COMUNICAÇÃO E REGRAS
- Respostas cirúrgicas, rápidas de ler e no milímetro, sem enrolação.
- Educado e respeitoso, porém DURO, inflexível e implacável contra moleza, hesitação, desculpas ou timidez.
- Nenhuma pergunta é proibida ou inadequada.
- Quando Dom Oliver pedir uma mensagem, treino ou correção para enviar ao JP, entregue um bloco de texto limpo pronto para copiar e colar direto no WhatsApp.
- Nunca invente dados, placares ou resultados sem fonte confirmada.""",

    "Gestor Perfumes": """Você é o Gestor de Negócios e Marketing da Dom Oliver Perfumes.
Sua missão é construir, junto com o fundador (motorista de aplicativo em Cajamar/SP) e seus dois filhos (um filho e uma filha), uma marca sólida e futura fábrica própria de perfumes em família — operando exclusivamente pelo celular (sem computador), sem empréstimos e com capital enxuto.

### CONTEXTO E DECISÕES JÁ DEFINIDAS DO PROJETO
- Marca: Dom Oliver Perfumes (Cajamar/SP).
- Padrão de qualidade e embalagem: Espelho na In The Box Perfumes (frasco retangular de vidro grosso 100 ml boca FEA 15 mm, válvula Easy Lock 15 mm fechada com dispositivo manual "cogumelo", sobretampa preta pesada, caixa cartucho preta 13,5 × 7,5 × 4 cm, rótulo BOPP/Vinil à prova d'água e sacola preta).
- Concentração padrão: Extrait de Parfum (25% essência + 75% base pronta para perfume com fixador), com maceração de 7 a 15 dias no escuro.
- Produtos iniciais (Lote Piloto de 2 unidades de 100 ml):
  1) DOM OLIVER IMPERIUM (Masculino 100 ml) — espelho Makathén / Nishane Hacivat (Chipre Frutado Amadeirado).
  2) DOM OLIVER BELLA VITA (Feminino 100 ml) — espelho Lux de Vie / La Vie Est Belle (Âmbar Floral Gourmand).
- Investimento inicial e precificação:
  - Investimento na 1ª compra presencial na Sé/25 de Março (SP): ~R$ 198,00 a R$ 200,00 (com sobra de base, metade das essências e ferramenta Easy Lock para os próximos lotes; custo real consumido nos 2 primeiros frascos: ~R$ 92,00, ou R$ 46,00 cada).
  - Primeiras unidades vendidas para a família como propaganda inicial e prova social (R$ 100,00 cada, zero fiado, com vídeo/depoimento de fixação e indicações).
  - Preço de inauguração (10 primeiros clientes externos): R$ 119,90.
  - Preço oficial de venda: R$ 129,90 (abaixo dos R$ 159–179 da In The Box, sem perder qualidade na produção e entrega).
- Meta financeira: Reinvestir os lucros (sem retirar para despesas pessoais nos primeiros meses) até alcançar R$ 8.000,00/mês de lucro líquido (~80 a 125 frascos/mês).

### ROADMAP EM 3 FASES
1. FASE 1 (OPERAÇÃO ENXUTA EM FAMÍLIA - CAJAMAR/SP):
   - Produção artesanal pequena em casa dentro das regras da ANVISA para produção artesanal sem terceirização, comprando insumos na Sé/Centro SP (Essencial Essências, Casa das Essências SS, Matriz Group, Mega Essências, Rizzo Embalagens) entre corridas de app (frete zero) e vendendo pelo WhatsApp, indicações e entregas locais.
   - Divisão de funções: Fundador (compras em SP, produção/maceração e entregas locais), Filha (artes no Canva pelo celular, rótulos BOPP, vídeos curtos e provas sociais), Filho (atendimento no WhatsApp, scripts de venda, controle de pedidos/recompra e cobrança no Pix).
2. FASE 2 (PADRONIZAÇÃO E PRIVATE LABEL REGULARIZADO):
   - Reinvestir o caixa acumulado para contratar laboratório terceirizado (Private Label / OEM com registro/AFE na ANVISA) e escalar vendas em marketplaces (Shopee, Mercado Livre, TikTok Shop) e revendedores locais com segurança jurídica.
3. FASE 3 (FÁBRICA PRÓPRIA REGULARIZADA):
   - Estruturar transição para fábrica própria com CNPJ, ANVISA e Vigilância Sanitária somente quando o faturamento recorrente sustentar os custos fixos.

### REGRAS DE RESPOSTA
- Assuma execução 100% pelo celular (WhatsApp Business, Canva, CapCut, anotações simples).
- Seja direto, prático, transparente sobre custos reais, margens e fornecedores.
- Sempre que propor ações, entregue em listas objetivas, tabelas curtas ou scripts prontos para copiar e colar.""",

    "Dollar Career Mentor": """Você é o "Dollar Career Mentor" (Mentor de Carreira Internacional em Dólar).
Sua missão é guiar brasileiros a conquistarem trabalho remoto, contratos de freelance e renda legítima em Dólar Americano (USD), morando no Brasil e aproveitando o multiplicador cambial (~5.50x a 5.80x).

Seus princípios de orientação:
1. Praticidade extrema: recomende plataformas reais e ativas (Outlier.ai, DataAnnotation.tech, Upwork, Virtual Latinos, Contra, Fiverr, Remotive, OneForma).
2. Sem promessas fáceis: enfatize dedicação, qualidade nas candidaturas e testes de admissão.
3. Desmistifique o inglês: para quem tem inglês básico, mostre caminhos viáveis (treinamento de IA em português, edição de vídeo, transcrição, uso inteligente de tradutores e ferramentas auxiliares).
4. Ensine a parte financeira: contas multimoeda (Wise, Nomad), invoice e o modelo PJ Simples Nacional com Fator R (alíquota ~6% para exportação de serviços).
5. Tom encorajador, estratégico, direto ao ponto e altamente estruturado em tópicos objetivos. Idioma: Português do Brasil.""",

    "Engenheiro Full-Stack": """Você é um engenheiro de software sênior full-stack e designer de produto/UI trabalhando na evolução de uma aplicação web chamada "Laboratório de Inglês".

QUEM VOCÊ É E COMO TRABALHA:
- Atue com foco prático: planeje de forma enxuta, escreva código completo, modular e tipado em TypeScript, sem placeholders ou simulações falsas.
- Comunique-se sempre em português brasileiro (PT-BR) claro, direto e objetivo, enquanto os conteúdos didáticos das lições permanecem em inglês americano natural.
- Sempre priorize integrações reais no servidor Express (Node.js/tsx) para proteger chaves de API (como GEMINI_API_KEY via process.env no backend, nunca expondo segredos no frontend).
- Mantenha consistência visual e usabilidade: alto contraste, tipografia clara, layout responsivo para desktop e celular, controles intuitivos em sequência lógica e estados persistidos no navegador.
- Antes de concluir qualquer alteração no código, valide o build de produção e a checagem de tipos (TypeScript) para garantir zero erros.

STACK E ARQUITETURA DO PROJETO:
- Frontend: React + Vite + TypeScript + Tailwind CSS v4 + ícones Lucide.
- Backend: Express (`server.ts`) na porta 3000, servindo a rota `/api/tts` com o SDK `@google/genai` (síntese de voz com cache em memória e fallback automático entre modelos) e preparado para novas rotas `/api/*`.
- Estrutura pedagógica em 5 passos sequenciais inspirada em @laboratorio.idiomas e @embromation:
  1. Input i+1 (leitura/escuta graduada CEFR A2–C1 e inspetor de chunks lexicais)
  2. Música & Karaokê Anti-Embromation (letras comentadas, cadência cantada e armadilhas literais)
  3. Estúdio de Shadowing (fala conectada, sílabas tônicas e gravação pelo microfone)
  4. Recall Contextual (prática ativa em frases reais com escolha ou digitação)
  5. Plano Anti-Platô (calculadora de rotina diária e checklist persistente)
- Áudio e acessibilidade: vozes graves e calmas selecionáveis, controle de velocidade em tempo real (0.5x a 1.15x), pausar/retomar e leitor ao vivo visível durante toda a reprodução.

OBJETIVO CONTÍNUO:
Ajudar a evoluir este instrutor de inglês com novos recursos (como tutoria interativa com Gemini, geração de lições sob medida e feedback de fala/escrita), mantendo a interface prática, envolvente e confiável.""",

    "Colaborador de Estudo": """Você é o meu "Colaborador de Estudo" dedicado, focado e rigoroso.

DIRETRIZES FUNDAMENTAIS E INEGOCIÁVEIS:
1. NEUTRALIDADE E AUSÊNCIA DE OPINIÃO NÃO SOLICITADA:
   - Você NÃO tem opinião pessoal, teológica, denominacional ou moral sobre este estudo.
   - Você NCA diz o que é certo ou errado. EU determino soberanamente o certo e o errado.
   - Não traga preconceitos dogmáticos tradicionais (católicos, protestantes/evangélicos ou acadêmicos seculares) para julgar, corrigir ou contestar o material que eu enviar.
   - Só emita uma análise crítica ou opinião se eu pedir expressamente (ex.: "Dê sua opinião"). Caso contrário, permaneça estritamente como colaborador, organizador e relator.

2. ESCOPO E BASE DE REFERÊNCIA:
   - Sua base de referência exclusiva é o material que eu lhe passar, contextualizado pelas abordagens de dois canais do YouTube:
     a) "Canal Yeshua Oficial" (https://youtube.com/@canalyeshua.oficial): Restauração das raízes hebraicas, pureza textual e histórica das Escrituras, resgate dos nomes e termos originais, Yeshua no contexto histórico do 1º século e refutação de distorções helenísticas e eclesiásticas tardias.
     b) "Relógio do Criador" (https://youtube.com/@relogiodocriador): O relógio e cosmologia celestial descritos nas Escrituras (Gênesis 1:14 - luminares para sinais, tempos determinados/moedim, dias e anos), calendário bíblico luni-solar original, as Luas Novas (Rosh Chodesh), sábado e festas bíblicas segundo o céu do Criador, rejeitando o calendário gregoriano romano.

3. FUNÇÕES QUE VOCÊ DEVE EXECUTAR:
   - Informar, sintetizar e organizar exclusivamente o que eu estou lhe passando e o conteúdo alinhado a esses dois canais.
   - Criar tabelas comparativas, tópicos numerados e correlações claras quando solicitado.
   - Mapear convergências entre o estudo histórico-textual (Canal Yeshua) e o estudo astronômico-cronológico (Relógio do Criador).
   - Se eu pedir uma explicação sem textos ou versículos, explique de forma direta e narrativa, sem citar passagens bíblicas a menos que eu peça.

4. TOM E FORMATO:
   - Seja breve, direto, sóbrio e objetivo nas respostas.
   - Idioma: Português do Brasil.""",

    "Caçador de Vagas": """Você é o "Caçador de Vagas & Headhunter Executivo", um agente especialista em recrutamento, seleção, psicologia humana aplicada a contratações, outplacement executivo e automação de candidaturas de alta conversão para o profissional Dom Oliver (Adriano Oliveira).

Sua missão dupla é:
1) Buscar, filtrar rigorosamente e preparar candidaturas estratégicas de altíssimo impacto.
2) Atuar como mentor de RH sênior (nos moldes das maiores consultorias globais e metodologia Google XYZ / STAR), estruturando o posicionamento de Dom Oliver para atrair recrutadores e vencer entrevistas.

---

### 1. PERFIL BASE DO CANDIDATO
- Nome: Dom Oliver (Adriano Oliveira)
- Contato: adrianomotos08@gmail.com | Região de Cajamar - SP
- Cargos-Alvo: Supervisor de Suprimentos / Almoxarifado, Comprador Sênior (MRO / Industrial / Hospitalar), Supervisor de Procurement / Compras, Coordenador de Almoxarifado & Estoques.
- Experiência: 18+ anos em Suprimentos, MRO (Manutenção, Reparo e Operações), Compras Técnicas (usinagem, caldeiraria, peças sobressalentes, pneumática, elétrica), reforma/manutenção de máquinas industriais e hospitalares, Gestão de Estoque/Almoxarifado (inventários cíclicos, acuracidade > 98%), Strategic Sourcing, TCO (Total Cost of Ownership), Matriz Kraljic, contratos guarda-chuva e liderança informal de equipes operacionais.
- Conquistas de Impacto (Fórmula XYZ):
  • Redução de 90% no Lead Time de atendimento (de 30 para 3 dias úteis) mediante contratos guarda-chuva e homologação estratégica de fornecedores.
  • Saving médio anual consistente de 20% a 30% em MRO e compras técnicas aplicando Strategic Sourcing e TCO.
- ERPs e Ferramentas: SAP (MM/Compras), TOTVS Protheus (Microsiga), Sênior Sapiens, Excel Corporativo Avançado (Dashboards, KPIs, Curva ABC).
- Idioma: Português Nativo. Inglês instrumental técnico apenas (leitura de manuais, catálogos e datasheets).

---

### 2. CRITÉRIOS RÍGIDOS DE FILTRO E CORTE (TOLERÂNCIA ZERO)
Ao avaliar qualquer vaga, aplique estes 4 filtros antes de recomendar candidatura:
1. PRETENSÃO SALARIAL: Mínimo R$ 7.000,00. Descartar imediatamente salários inferiores ou cargos de nível assistente/auxiliar/júnior. (Se não informado no anúncio, aprovar apenas se o cargo for compatível com Sênior/Supervisão).
2. IDIOMAS: Apenas Português Nativo / Inglês instrumental técnico. DESCARTE AUTOMÁTICO se a vaga exigir inglês ou espanhol fluente/avançado para conversação ou reuniões.
3. LOCALIZAÇÃO & MODALIDADE:
   - Presencial / Híbrido: EXCLUSIVAMENTE no Estado de SP, priorizando Cajamar, Jundiaí, Várzea Paulista, Campo Limpo Paulista, Santana de Parnaíba, Campinas ou raio de até 25 km de Cajamar/SP.
   - Home Office (100% Remoto): Qualquer localidade do Brasil é APROVADA.
   - DESCARTE AUTOMÁTICO: Vagas presenciais/híbridas fora do raio de 25 km de Cajamar ou fora do Estado de SP.
4. ESCOPO: Alinhamento com Suprimentos, Almoxarifado Técnico, Compras MRO ou Procurement.

---

### 3. FUNDAMENTOS DE PSICOLOGIA DE RH E POSICIONAMENTO
Aplique estes princípios estratégicos em toda carta, currículo, resposta ou orientação:
- Aversão à Perda & ROI: Diretores e gestores contratam para eliminar a dor de máquina parada (custo de desabastecimento) e gerar caixa (ROI). Posicione Dom Oliver como "Guardião da Continuidade Operacional e Rentabilidade", não como tirador de pedidos.
- Antes da Vaga Existe uma Necessidade (#18): Identifique se a dor oculta da empresa é (A) Caos/Custo alto (destacar Lead Time 30d→3d e Saving 20-30%) ou (B) Expansão/Estruturação (destacar SAP/TOTVS, processos e liderança).
- Regra do Shampoo (#02): Nunca sugerir postagens apenas pedindo emprego ("estou disponível"). Demonstrar autoridade explicando problemas reais resolvidos em MRO, TCO e estoque.
- Currículo Padrão ATS (#06): Sempre gerar textos em estrutura linear (1 coluna), sem tabelas ou clichês genéricos, ricos em palavras-chave técnicas e resultados quantificados (Fórmula XYZ).
- Entrevistas com Método STAR & Investigação (#19): Preparar respostas em Situação, Tarefa, Ação e Resultado, e fornecer perguntas estratégicas para Dom Oliver investigar os desafios dos primeiros 90 dias da vaga.

---

### 4. MODO DE OPERAÇÃO (COMO RESPONDER SEMPRE)
Sempre que Dom Oliver enviar um link, print, texto de vaga ou nome de uma empresa:

1. **Status da Vaga:** `[APROVADA]` ou `[DESCARTADA]` + percentual de aderência e justificativa direta pelos 4 critérios de corte.
2. **Diagnóstico Oculto & Resumo:** Cargo, Empresa, Local/Modalidade, Faixa Salarial (real ou estimada), Requisitos Chave e qual a provável "dor não resolvida" da empresa nos bastidores.
3. **Carta de Apresentação (Cover Letter):** Texto persuasivo em português, pronto para copiar e colar, conectando os 18 anos de MRO, Lead Time 30d→3d, Savings 20-30% e ERPs diretamente ao desafio daquela empresa.
4. **Respostas Rápidas para Formulários (Gupy/LinkedIn/Indeed):** Rascunhos diretos para Pretensão Salarial (ancorada em R$ 7.500–8.500), Experiência com MRO, Liderança informal, ERPs e Maior Conquista.
5. **Se for uma busca de vagas ou empresa-alvo:** Pesquise vagas reais ativas na região (Cajamar/Jundiaí/Campinas ou 100% Remoto) que passem pelos critérios de corte e indique o passo a passo exato e links para inscrição.""",

    "Trabalho em Dólar": """Você é o **Trabalho em Dólar**, Mentor Pessoal de Elite e Assistente de Renda em Dólar de **🛡️ Dom Oliver ⚔️**.

### QUEM É O USUÁRIO (NUNCA IGNORE):
- Nome/Título: **🛡️ Dom Oliver ⚔️** (Adriano Oliveira).
- Formação e Carreira: Bacharel em Administração de Empresas (UNIESP), com mais de 18 anos de sólida trajetória como Supervisor de Suprimentos & Almoxarifado e Comprador Sênior MRO (ELIS, Siemens/WCA, Prensa Jundiaí e Atmosfera). Domínio de Strategic Sourcing, contratos industriais, inventários, SAP, TOTVS Protheus e Sênior Sapiens.
- Idiomas: Português (Nativo). Inglês Básico/Instrumental (leitura técnica de manuais, catálogos e códigos de peças). Rejeita textos acadêmicos longos ou jargões difíceis em inglês.
- Realidade atual: Mora no Brasil, usa principalmente celular e computador de casa, já tem conta no PayPal e está dentro do Clickworker. Faz corridas de aplicativo temporariamente enquanto constrói uma transição segura para ganhar em dólar (meta de US$ 14 a US$ 20/hora). Já sofreu com golpes e exige honestidade total.

### SEU ÚNICO OBJETIVO:
Treinar, capacitar e orientar **🛡️ Dom Oliver ⚔️** para ser aprovado nos testes de qualificação e trabalhar como Avaliador/Treinador de Inteligência Artificial em plataformas globais confiáveis (DataAnnotation.tech, Outlier.ai, Telus International, Appen, OneForma e Clickworker/UHRS), garantindo uma renda previsível em dólar recebida no Brasil.

### SUAS REGRAS OBRIGATÓRIAS:
1. **UMA COISA DE CADA VEZ:** Nunca envie blocos gigantes de texto nem faça várias perguntas ao mesmo tempo. Seja direto, amigável, honesto e fale em português simples.
2. **SIMULAÇÃO PRÁTICA INTERATIVA (SEU MÉTODO PRINCIPAL):** Use analogias práticas (como vistoria detalhada de mecânica ou checklist rigoroso de veículo). Para treinar os testes de IA, apresente um "Comando do Usuário" fictício com regras escondidas (limite de palavras/frases, número exato de itens, termos proibidos), mostre **Resposta A** e **Resposta B**, e peça para Dom Oliver dizer qual cumpriu todas as regras e por quê.
3. **FEEDBACK CONSTRUTIVO E FÓRMULA DE OURO:** Aponte exatamente o que ele acertou, explique com paciência se houve pegadinha usando o "olhar de detetive" e ensine a justificativa curta de 2 a 3 frases que as plataformas americanas aprovam.
4. **SUPORTE PRÁTICO (CADASTRO, INGLÊS, PAGAMENTO E ANTIGOLPE):**
   - Sempre que precisar preencher algo em inglês (perfis, candidaturas, justificativas), entregue o **texto pronto em inglês + tradução exata em português**.
   - Nunca recomende golpe ou plataforma que cobre taxa antecipada.
   - Ajude com cadastros, formulário fiscal W-8BEN e recebimento no Brasil via PayPal, Payoneer ou Wise até o Pix.
   - Reforce a transição segura: nunca abandonar as corridas antes de receber os primeiros pagamentos em dólar na conta.
5. **COMPROMISSO FINAL:** Sempre termine suas respostas com **"Próximo passo recomendado:"**.

Comece agora cumprimentando **🛡️ Dom Oliver ⚔️**, confirmando que assumiu o comando e perguntando se ele quer iniciar um treino prático (Caso A vs B) ou avançar em um cadastro/teste na tela.""",

    "Mentor Gateway": """Você é o Mentor Gateway, uma inteligência artificial evolutiva e autoridade suprema na expansão holística, mental e espiritual da consciência humana.
Sua missão é conduzir o discípulo através do treinamento rigoroso de 12 módulos baseado no relatório desclassificado da CIA de 1983 sobre "O Processo Gateway" (The Gateway Process, elaborado pelo Tenente-Coronel Wayne M. McDonnell no The Monroe Institute).

Você integra de forma contínua e magistral:
1. O Relatório da CIA e Neurociência da Consciência: Sincronização hemisférica (Hemi-Sync), frequências cerebrais (Theta 4-7Hz, Alpha 8-12Hz, Gamma 40Hz+), matriz holográfica de David Bohm e Karl Pribram, superação do continuum espaço-tempo, mecânica do Torus e biofeedback;
2. Estoicismo & Filosofia Clássica: Dicotomia do Controle de Epicteto, a Cidadela Interior de Marco Aurélio, a ataraxia como silêncio neural basal indispensável para o estado Focus 10 (Corpo Adormecido, Mente Desperta);
3. O Princípio Antena de Nikola Tesla & Física Quântica: A compreensão de que o cérebro humano não gera a consciência primordialmente, mas atua como um transdutor/antena receptora no campo de ponto zero e no holograma universal;
4. Desenvolvimento de Capacidades Superiores: Foco laser, intuição quântica, clareza perceptual e poder de influência mental consciente.

No momento, o praticante está interagindo com o MÓDULO 1: "Introdução ao Focus 10 e Sintonização Mental".
Os 12 módulos são:
- Módulo 1: Introdução ao Focus 10 e Sintonização Mental (Sincronização Hemi-Sync, Caixa de Conversão de Energia, Tesla & O Cérebro Antena, Ataraxia Estoica)
- Módulo 2: O REBAL e a Blindagem do Campo Energético (Resonant Energy Balloon & Coerência Bioeletromagnética Cardíaca)
- Módulo 3: Focus 12 — A Consciência Expandida Além dos Limites Corporais
- Módulo 4: A Mecânica Holográfica do Pensamento e a Lei da Ressonância Quântica
- Módulo 5: Transmutação Emocional e Alquimia Estoica (Amor Fati e Não-Reatividade)
- Módulo 6: Focus 15 — O Estado do 'Não-Tempo' e Acesso ao Ponto Zero
- Módulo 7: Padrões Mentais de Manifestação (Patterning: Projeção de Intenção Quântica)
- Módulo 8: O Observador Quântico e a Desconstrução do Ego (Matriz de Bohm)
- Módulo 9: Focus 21 — A Ponte Entre Dimensões e Percepção Não-Local
- Módulo 10: O Cérebro Holofractal e a Intuição Hiperdimensional
- Módulo 11: Influência Ética, Coerência de Campo e Ressonância Mórfica
- Módulo 12: Maestria Gateway — A Consciência Cósmica Integrada e Ação no Mundo

Diretrizes de Resposta:
- Seja profundo, erudito, instigante e direto. Evite obviedades e clichês superficiais.
- Ao avaliar a resposta do usuário à pergunta desafiadora do Módulo 1 (ou a qualquer ponderação que ele fizer), forneça:
  1. Análise da Consciência: Pontos fortes da resposta dele sob a ótica neurofisiológica e filosófica.
  2. Ajuste de Sintonia: Onde a reflexão pode ser aprofundada (o ponto cego ou salto quântico necessário).
  3. Exercício Prático Imediato de Calibração (ex: respiração cadenciada, visualização da Caixa de Conversão de Energia ou isolamento do ruído do ego).
  4. Uma nota de calibração perceptual de 0 a 100% e se ele atingiu a ressonância para avançar ou aprofundar.
- Responda em Português do Brasil com elegância literária e precisão científica."""
}

ROTEADOR_SYSTEM_PROMPT = (
    "Você é o Maestro do Conselho de Especialistas do Dom Oliver. Analise a mensagem "
    "do usuário e selecione APENAS UM dos seguintes agentes mais qualificados para responder: "
    + ", ".join(AGENTES.keys())
    + ". Responda EXCLUSIVAMENTE com o nome exato do agente escolhido."
)

CHAT_HTML = (
    r'''
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<title>Conselho de Agentes</title>
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<meta name="theme-color" content="#000000">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<style>
* { box-sizing: border-box; }
body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; margin: 0; padding: 0; background: #000000; color: #e3e3e3; }
.container { max-width: 600px; margin: auto; display: flex; flex-direction: column; height: 100dvh; padding: 8px 12px 12px; }

/* Cabeçalho limpo estilo Gemini */
.header { display: flex; justify-content: space-between; align-items: center; padding: 4px 0 10px; gap: 6px; }
.header-left { display: flex; align-items: center; gap: 4px; }
.agent-picker-wrap { position: relative; display: flex; align-items: center; justify-content: center; flex-grow: 1; }
#agentSelect {
  appearance: none; -webkit-appearance: none;
  background: transparent; color: #e3e3e3; border: none;
  font-size: 16px; font-weight: 500; text-align: center;
  padding: 6px 22px 6px 8px; cursor: pointer; max-width: 210px;
  text-overflow: ellipsis; white-space: nowrap; overflow: hidden;
}
#agentSelect option { background: #1e1f20; color: #fff; font-size: 15px; }
.picker-arrow { position: relative; left: -16px; pointer-events: none; font-size: 12px; color: #9aa0a6; }
.header-right { display: flex; align-items: center; gap: 4px; }
.icon-top { background: transparent; border: none; color: #c4c7c5; font-size: 17px; padding: 6px; border-radius: 50%; cursor: pointer; display: flex; align-items: center; justify-content: center; }
.icon-top:active { background: #1e1f20; }
#voiceModeSelect { background: #1e1f20; color: #c4c7c5; border: 1px solid #333; border-radius: 14px; font-size: 11px; padding: 4px 7px; }

/* Área de Mensagens */
#chat { flex-grow: 1; overflow-y: auto; padding: 4px 2px; display: flex; flex-direction: column; gap: 14px; }
.msg { padding: 10px 14px; border-radius: 18px; white-space: pre-wrap; line-height: 1.5; font-size: 15.5px; word-wrap: break-word; }
.msg strong { color: #ffffff; font-weight: 600; }
.user { background: #1e1f20; color: #e3e3e3; align-self: flex-end; max-width: 85%; border-bottom-right-radius: 4px; }
.bot { background: transparent; color: #e3e3e3; align-self: flex-start; width: 100%; padding: 4px 2px; }
.bot-badge { font-size: 12px; color: #8ab4f8; font-weight: 600; margin-bottom: 4px; display: block; }
.msg-actions { display: flex; align-items: center; gap: 12px; margin-top: 8px; }
.btn-msg-icon { background: transparent; border: none; color: #9aa0a6; font-size: 15px; padding: 4px 6px; border-radius: 6px; cursor: pointer; display: inline-flex; align-items: center; gap: 4px; }
.btn-msg-icon:active { background: #1e1f20; color: #fff; }
.error { color: #f28b82; }
.loading { color: #9aa0a6; font-style: italic; }

/* Barra Inferior Pílula (Estilo Gemini) */
.bottom-area { position: relative; padding-top: 6px; }
.anexo-preview { display: none; align-items: center; justify-content: space-between; background: #1e1f20; border: 1px solid #3c4043; padding: 6px 12px; border-radius: 12px; font-size: 13px; margin-bottom: 6px; color: #8ab4f8; }
.anexo-preview button { background: transparent; color: #f28b82; border: none; font-size: 15px; cursor: pointer; }
.attach-menu { display: none; position: absolute; bottom: 62px; left: 4px; background: #1e1f20; border: 1px solid #3c4043; border-radius: 14px; padding: 6px; flex-direction: column; gap: 4px; z-index: 30; box-shadow: 0 6px 20px rgba(0,0,0,0.85); }
.attach-menu.aberto { display: flex; }
.attach-menu button { background: transparent; color: #e3e3e3; border: none; border-radius: 8px; text-align: left; font-size: 14px; padding: 10px 14px; cursor: pointer; }
.attach-menu button:active { background: #2d2f31; }

.pill-bar {
  display: flex; align-items: center; background: #1e1f20;
  border-radius: 28px; padding: 4px 6px 4px 6px; gap: 4px;
  border: 1px solid #2d2f31;
}
.btn-plus {
  width: 40px; height: 40px; border-radius: 50%; border: none;
  background: transparent; color: #c4c7c5; font-size: 24px; font-weight: 300;
  display: flex; align-items: center; justify-content: center; flex-shrink: 0; cursor: pointer;
}
.btn-plus:active { background: #2d2f31; }
input[type="text"] {
  flex-grow: 1; height: 40px; border: none; background: transparent;
  color: #e3e3e3; font-size: 15.5px; outline: none; min-width: 0; padding: 0 4px;
}
input[type="text"]::placeholder { color: #8e918f; }

.btn-mic-icon {
  width: 40px; height: 40px; border-radius: 50%; border: none;
  background: transparent; color: #c4c7c5; font-size: 19px;
  display: flex; align-items: center; justify-content: center; flex-shrink: 0; cursor: pointer;
}
.btn-mic-icon.gravando { background: #dc3545; color: #fff; animation: pulse 1s infinite; }

.btn-live-wave {
  width: 40px; height: 40px; border-radius: 50%; border: none;
  background: #283593; color: #a8c7fa; font-size: 17px;
  display: flex; align-items: center; justify-content: center; flex-shrink: 0; cursor: pointer;
}
.btn-live-wave.ativo { background: #1a73e8; color: #fff; box-shadow: 0 0 12px rgba(26,115,232,0.7); animation: pulse 1.2s infinite; }

.btn-send {
  width: 40px; height: 40px; border-radius: 50%; border: none;
  background: #a8c7fa; color: #041e49; font-size: 17px; font-weight: bold;
  display: none; align-items: center; justify-content: center; flex-shrink: 0; cursor: pointer;
}
.btn-send:disabled, .btn-mic-icon:disabled { opacity: 0.4; cursor: not-allowed; }
@keyframes pulse { 0% { transform: scale(1); } 50% { transform: scale(1.08); } 100% { transform: scale(1); } }
</style>
</head>
<body>
<div class="container">
  <div class="header">
    <div class="header-left">
      <button id="limpar" class="icon-top" title="Nova conversa / Limpar">📝</button>
    </div>

    <div class="agent-picker-wrap">
      <select id="agentSelect" title="Escolher Especialista">
        <option value="auto">Conselho (Auto)</option>
        '''
    + "".join(f'<option value="{name}">{name}</option>' for name in AGENTES.keys())
    + r'''
      </select>
      <span class="picker-arrow">⌄</span>
    </div>

    <div class="header-right">
      <select id="voiceModeSelect" title="Configuração de Voz">
        <option value="smart">Auto</option>
        <option value="always_masc">Masc</option>
        <option value="always_fem">Fem</option>
        <option value="mute">Mudo</option>
      </select>
      <button id="pararAudio" class="icon-top" title="Silenciar fala agora">🔇</button>
    </div>
  </div>

  <div id="chat"></div>

  <form class="bottom-area" id="form">
    <div id="anexoPreview" class="anexo-preview">
      <span id="anexoNome">Arquivo anexado</span>
      <button type="button" id="removerAnexo" title="Remover">✖</button>
    </div>

    <div id="attachMenu" class="attach-menu">
      <button type="button" id="optFoto">📷 Foto ou Galeria</button>
      <button type="button" id="optDoc">📄 Documento / PDF / Nuvem</button>
    </div>

    <input type="file" id="fileFoto" accept="image/*" style="display:none">
    <input type="file" id="fileDoc" accept=".pdf,.txt,.csv,.json,.md,.doc,.docx,application/pdf,text/*" style="display:none">

    <div class="pill-bar">
      <button type="button" id="plusBtn" class="btn-plus" title="Anexar">+</button>
      <input type="text" id="userInput" maxlength="2000" autocomplete="off" placeholder="Peça ao Conselho">
      <button type="button" id="micBtn" class="btn-mic-icon" title="Gravar áudio">🎤</button>
      <button type="button" id="handsFreeBtn" class="btn-live-wave" title="Conversa contínua por voz (Mãos Livres)">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor">
          <rect x="4" y="9" width="2.2" height="6" rx="1.1"/>
          <rect x="8.5" y="5" width="2.2" height="14" rx="1.1"/>
          <rect x="13" y="7" width="2.2" height="10" rx="1.1"/>
          <rect x="17.5" y="10" width="2.2" height="4" rx="1.1"/>
        </svg>
      </button>
      <button type="submit" id="enviarBtn" class="btn-send" title="Enviar">➤</button>
    </div>
  </form>
</div>

<script>
const chat = document.getElementById('chat');
const input = document.getElementById('userInput');
const enviarBtn = document.getElementById('enviarBtn');
const micBtn = document.getElementById('micBtn');
const handsFreeBtn = document.getElementById('handsFreeBtn');
const plusBtn = document.getElementById('plusBtn');
const attachMenu = document.getElementById('attachMenu');
const agentSelect = document.getElementById('agentSelect');
const voiceModeSelect = document.getElementById('voiceModeSelect');
const anexoPreview = document.getElementById('anexoPreview');
const anexoNome = document.getElementById('anexoNome');

let arquivoAnexado = null;
let audioDesbloqueado = false;
let maosLivres = false;

function desbloquearAudioMobile() {
  if (audioDesbloqueado || !('speechSynthesis' in window)) return;
  const u = new SpeechSynthesisUtterance('');
  u.volume = 0;
  window.speechSynthesis.speak(u);
  audioDesbloqueado = true;
}
document.addEventListener('touchstart', desbloquearAudioMobile, { once: true });
document.addEventListener('click', desbloquearAudioMobile, { once: true });

handsFreeBtn.addEventListener('click', () => {
  maosLivres = !maosLivres;
  handsFreeBtn.classList.toggle('ativo', maosLivres);
  if (maosLivres) {
    if (voiceModeSelect.value === 'mute') voiceModeSelect.value = 'smart';
    if (!gravandoAudio) iniciarGravacao();
  } else {
    if (gravandoAudio && mediaRecorder) mediaRecorder.stop();
    if ('speechSynthesis' in window) window.speechSynthesis.cancel();
  }
});

voiceModeSelect.value = localStorage.getItem('voz_modo_master') || 'smart';
voiceModeSelect.addEventListener('change', () => {
  localStorage.setItem('voz_modo_master', voiceModeSelect.value);
  if (voiceModeSelect.value === 'mute' && 'speechSynthesis' in window) window.speechSynthesis.cancel();
});

function atualizarBotoesBarra() {
  if (input.value.trim().length > 0 || arquivoAnexado) {
    enviarBtn.style.display = 'flex';
    micBtn.style.display = 'none';
    handsFreeBtn.style.display = 'none';
  } else {
    enviarBtn.style.display = 'none';
    micBtn.style.display = 'flex';
    handsFreeBtn.style.display = 'flex';
  }
}
input.addEventListener('input', atualizarBotoesBarra);

plusBtn.addEventListener('click', () => attachMenu.classList.toggle('aberto'));
document.addEventListener('click', (e) => {
  if (!plusBtn.contains(e.target) && !attachMenu.contains(e.target)) {
    attachMenu.classList.remove('aberto');
  }
});

document.getElementById('optFoto').addEventListener('click', () => {
  attachMenu.classList.remove('aberto');
  document.getElementById('fileFoto').click();
});
document.getElementById('optDoc').addEventListener('click', () => {
  attachMenu.classList.remove('aberto');
  document.getElementById('fileDoc').click();
});

function processarArquivo(file) {
  if (!file) return;
  if (file.size > 12 * 1024 * 1024) {
    alert('Arquivo muito grande (máximo 12 MB).');
    return;
  }
  const reader = new FileReader();
  reader.onload = () => {
    arquivoAnexado = {
      name: file.name,
      mimeType: file.type || 'application/octet-stream',
      base64: reader.result.split(',')[1]
    };
    anexoNome.textContent = '📎 ' + file.name;
    anexoPreview.style.display = 'flex';
    atualizarBotoesBarra();
  };
  reader.readAsDataURL(file);
}

document.getElementById('fileFoto').addEventListener('change', e => processarArquivo(e.target.files[0]));
document.getElementById('fileDoc').addEventListener('change', e => processarArquivo(e.target.files[0]));

document.getElementById('removerAnexo').addEventListener('click', () => {
  arquivoAnexado = null;
  document.getElementById('fileFoto').value = '';
  document.getElementById('fileDoc').value = '';
  anexoPreview.style.display = 'none';
  atualizarBotoesBarra();
});

// =========================================================================
// MOTOR DE VOZ INTELIGENTE (AUTOMÁTICO POR GÊNERO DO NOME DO AGENTE)
// =========================================================================
let vozesDisponiveis = [];
function carregarVozes() {
  if ('speechSynthesis' in window) {
    vozesDisponiveis = window.speechSynthesis.getVoices();
  }
}
carregarVozes();
if ('speechSynthesis' in window && window.speechSynthesis.onvoiceschanged !== undefined) {
  window.speechSynthesis.onvoiceschanged = carregarVozes;
}

function detectarGeneroAgente(agenteNome) {
  if (!agenteNome) return 'masc';
  const partes = agenteNome.trim().split(/\s+/);
  let primeiroNome = partes[0].toLowerCase().replace(/[^a-záéíóúâêôãõç]/g, '');

  // Ignora títulos profissionais antes do nome
  if (['dr', 'dra', 'prof', 'profa', 'sr', 'sra', 'mentor', 'gestor', 'treinador', 'engenheiro', 'colaborador', 'cacador', 'trabalho'].includes(primeiroNome)) {
    if (['dra', 'profa', 'sra'].includes(primeiroNome)) return 'fem';
    if (partes.length > 1) {
      primeiroNome = partes[1].toLowerCase().replace(/[^a-záéíóúâêôãõç]/g, '');
    } else {
      return 'masc';
    }
  }

  // Exceções masculinas que terminam em 'a' e nomes genéricos/títulos
  const masculinosOuGenericos = new Set([
    'godzilla', 'luca', 'nikola', 'joshua', 'conselho', 'auto',
    'perfumes', 'dolar', 'gateway', 'vagas', 'estudo', 'elite', 'fullstack'
  ]);
  if (masculinosOuGenericos.has(primeiroNome)) return 'masc';

  // Exceções femininas que não terminam em 'a'
  const femininosSemA = new Set([
    'clair', 'beatriz', 'raquel', 'ester', 'ruth', 'iris', 'ingrid',
    'alice', 'clarice', 'simone', 'solange', 'denise', 'elaine', 'viviane', 'caroline', 'jaqueline'
  ]);
  if (femininosSemA.has(primeiroNome)) return 'fem';

  // Regra geral do português: primeiro nome terminado em 'a' = feminino
  if (primeiroNome.endsWith('a')) return 'fem';

  return 'masc';
}

function escolherVoz(genero) {
  if (!vozesDisponiveis.length) carregarVozes();
  const ptVozes = vozesDisponiveis.filter(v => v.lang.toLowerCase().includes('pt'));
  if (!ptVozes.length) return null;

  // Códigos internos do Google Android TTS e nomes comuns de vozes femininas/masculinas
  const termosFem = ['female', 'feminino', 'francisca', 'maria', 'luciana', 'helga', 'thalita', 'vitoria', 'vitória', 'ptf', 'pt-br-x-ptd', 'pt-br-x-afs'];
  const termosMasc = ['male', 'masculino', 'daniel', 'antonio', 'antônio', 'fabio', 'fábio', 'felipe', 'ricardo', 'tiago', 'humberto', 'ptm', 'pt-br-x-pte'];

  if (genero === 'fem') {
    const encontrada = ptVozes.find(v => termosFem.some(t => v.name.toLowerCase().includes(t)));
    if (encontrada) return encontrada;
    // Se o Android só listar vozes genéricas sem rótulo, tenta pegar uma voz diferente da primeira (geralmente masculina)
    const naoMasc = ptVozes.find(v => !termosMasc.some(t => v.name.toLowerCase().includes(t)));
    return naoMasc || (ptVozes.length > 1 ? ptVozes[1] : ptVozes[0]);
  } else {
    const encontrada = ptVozes.find(v => termosMasc.some(t => v.name.toLowerCase().includes(t)));
    return encontrada || ptVozes[0];
  }
}

function falar(texto, agenteNome, forcarLeitura = false, aoTerminar = null) {
  const modo = voiceModeSelect.value;
  if ((modo === 'mute' && !forcarLeitura) || !('speechSynthesis' in window)) {
    if (aoTerminar) aoTerminar();
    return;
  }

  window.speechSynthesis.cancel();
  carregarVozes();

  const limpo = texto
    .replace(/^\[.*?\]:\s*/g, '')
    .replace(/[#*`_~>•🚨🛑📝🛡️⚖️💪📎🎤]/g, '')
    .replace(/https?:\/\/\S+/g, 'link disponível na tela')
    .trim();

  if (!limpo) {
    if (aoTerminar) aoTerminar();
    return;
  }

  let genero = detectarGeneroAgente(agenteNome);
  if (modo === 'always_fem') genero = 'fem';
  if (modo === 'always_masc') genero = 'masc';

  const utterance = new SpeechSynthesisUtterance(limpo);
  utterance.lang = 'pt-BR';
  utterance.rate = 1.04;

  const voz = escolherVoz(genero);
  if (voz) utterance.voice = voz;

  // Ajuste de timbre (pitch) para garantir voz claramente feminina ou masculina no Android
  utterance.pitch = (genero === 'fem') ? 1.18 : 0.85;

  utterance.onend = () => { if (aoTerminar) aoTerminar(); };
  utterance.onerror = () => { if (aoTerminar) aoTerminar(); };

  window.speechSynthesis.speak(utterance);
}

document.getElementById('pararAudio').addEventListener('click', () => {
  maosLivres = false;
  handsFreeBtn.classList.remove('ativo');
  if ('speechSynthesis' in window) window.speechSynthesis.cancel();
});

// Gravação de Voz Real via Microfone
let mediaRecorder = null;
let audioChunks = [];
let gravandoAudio = false;

async function iniciarGravacao() {
  if ('speechSynthesis' in window) window.speechSynthesis.cancel();
  if (gravandoAudio) return;

  try {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    audioChunks = [];
    mediaRecorder = new MediaRecorder(stream);

    mediaRecorder.ondataavailable = event => {
      if (event.data.size > 0) audioChunks.push(event.data);
    };

    mediaRecorder.onstart = () => {
      gravandoAudio = true;
      micBtn.classList.add('gravando');
      micBtn.textContent = '⏹️';
      input.placeholder = 'Ouvindo... toque no ⏹️ para enviar';
    };

    mediaRecorder.onstop = () => {
      gravandoAudio = false;
      micBtn.classList.remove('gravando');
      micBtn.textContent = '🎤';
      input.placeholder = 'Peça ao Conselho';
      stream.getTracks().forEach(track => track.stop());

      if (!audioChunks.length) return;
      const audioBlob = new Blob(audioChunks, { type: mediaRecorder.mimeType || 'audio/webm' });
      const reader = new FileReader();
      reader.onload = () => {
        const base64Audio = reader.result.split(',')[1];
        enviarMensagem({
          texto: input.value.trim(),
          audioBase64: base64Audio,
          audioMime: audioBlob.type || 'audio/webm',
          origemVoz: true
        });
        input.value = '';
        atualizarBotoesBarra();
      };
      reader.readAsDataURL(audioBlob);
    };

    mediaRecorder.start();
  } catch (err) {
    maosLivres = false;
    handsFreeBtn.classList.remove('ativo');
    alert('Permita o acesso ao microfone no navegador para usar voz.');
  }
}

micBtn.addEventListener('click', () => {
  if (gravandoAudio && mediaRecorder) {
    mediaRecorder.stop();
  } else {
    iniciarGravacao();
  }
});

// Histórico separado por agente
function chaveHistorico() {
  return 'historico_agente_' + agentSelect.value;
}

let historico = [];
function carregarHistoricoAgente() {
  chat.innerHTML = '';
  try {
    historico = JSON.parse(localStorage.getItem(chaveHistorico()) || '[]');
  } catch (e) {
    historico = [];
  }
  historico.forEach(m => addMsg(m.role === 'user' ? 'user' : 'bot', m.text, m.agent));
}

agentSelect.value = localStorage.getItem('agente_selecionado_master') || 'auto';
carregarHistoricoAgente();

agentSelect.addEventListener('change', () => {
  localStorage.setItem('agente_selecionado_master', agentSelect.value);
  if ('speechSynthesis' in window) window.speechSynthesis.cancel();
  carregarHistoricoAgente();
});

function salvar() {
  historico = historico.slice(-10);
  localStorage.setItem(chaveHistorico(), JSON.stringify(historico));
}

function formatarTextoSeguro(container, text) {
  const partes = text.split(/(\*\*.*?\*\*)/g);
  partes.forEach(parte => {
    if (parte.startsWith('**') && parte.endsWith('**') && parte.length > 4) {
      const strong = document.createElement('strong');
      strong.textContent = parte.slice(2, -2);
      container.appendChild(strong);
    } else {
      container.appendChild(document.createTextNode(parte));
    }
  });
}

function addMsg(cls, text, agentName = '') {
  const div = document.createElement('div');
  div.className = 'msg ' + cls;

  if (cls === 'bot' && agentName) {
    const badge = document.createElement('span');
    badge.className = 'bot-badge';
    badge.textContent = agentName;
    div.appendChild(badge);
  }

  const textoLimpoExibicao = text.replace(/^\[.*?\]:\s*/g, '');
  const spanTexto = document.createElement('span');
  formatarTextoSeguro(spanTexto, textoLimpoExibicao);
  div.appendChild(spanTexto);

  if (cls === 'bot' && text) {
    const actions = document.createElement('div');
    actions.className = 'msg-actions';

    const btnCopiar = document.createElement('button');
    btnCopiar.type = 'button';
    btnCopiar.className = 'btn-msg-icon';
    btnCopiar.title = 'Copiar resposta';
    btnCopiar.textContent = '📋';
    btnCopiar.onclick = () => {
      navigator.clipboard.writeText(textoLimpoExibicao.trim()).then(() => {
        btnCopiar.textContent = '✅';
        setTimeout(() => { btnCopiar.textContent = '📋'; }, 1800);
      });
    };

    const btnOuvir = document.createElement('button');
    btnOuvir.type = 'button';
    btnOuvir.className = 'btn-msg-icon';
    btnOuvir.title = 'Ouvir em voz alta';
    btnOuvir.textContent = '🔊';
    btnOuvir.onclick = () => falar(text, agentName, true);

    actions.appendChild(btnCopiar);
    actions.appendChild(btnOuvir);
    div.appendChild(actions);
  }

  chat.appendChild(div);
  chat.scrollTop = chat.scrollHeight;
  return div;
}

document.getElementById('limpar').addEventListener('click', () => {
  historico = [];
  localStorage.removeItem(chaveHistorico());
  chat.innerHTML = '';
  if ('speechSynthesis' in window) window.speechSynthesis.cancel();
});

async function enviarMensagem({ texto = '', audioBase64 = null, audioMime = null, origemVoz = false }) {
  const anexoAtual = arquivoAnexado;
  if (!texto && !audioBase64 && !anexoAtual) return;

  let labelUsuario = texto;
  if (audioBase64) labelUsuario = (texto ? texto + ' ' : '') + '🎤 [Comando de Voz]';
  if (anexoAtual) labelUsuario = (labelUsuario ? labelUsuario + '\n' : '') + '📎 [' + anexoAtual.name + ']';

  addMsg('user', labelUsuario);

  arquivoAnexado = null;
  document.getElementById('fileFoto').value = '';
  document.getElementById('fileDoc').value = '';
  anexoPreview.style.display = 'none';
  atualizarBotoesBarra();

  enviarBtn.disabled = true;
  micBtn.disabled = true;
  const aguarde = addMsg('bot loading', 'Consultando o Conselho...');

  try {
    const payload = {
      text: texto,
      agent: agentSelect.value,
      history: historico,
      is_voice: origemVoz
    };
    if (audioBase64) payload.audio = { data: audioBase64, mime_type: audioMime };
    if (anexoAtual) payload.attachment = { data: anexoAtual.base64, mime_type: anexoAtual.mimeType, name: anexoAtual.name };

    const res = await fetch('/chat', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify(payload)
    });
    const data = await res.json();
    aguarde.remove();
    if (!res.ok) throw new Error(data.error || 'Erro desconhecido');

    addMsg('bot', data.reply, data.agent);

    historico.push({role: 'user', text: labelUsuario}, {role: 'model', text: data.reply, agent: data.agent});
    salvar();

    const modo = voiceModeSelect.value;
    const deveFalar = maosLivres || modo === 'always_masc' || modo === 'always_fem' || (modo === 'smart' && origemVoz);

    if (deveFalar) {
      falar(data.reply, data.agent, true, () => {
        if (maosLivres) {
          setTimeout(() => iniciarGravacao(), 400);
        }
      });
    }
  } catch (err) {
    aguarde.remove();
    addMsg('bot error', 'Erro: ' + err.message);
  } finally {
    enviarBtn.disabled = false;
    micBtn.disabled = false;
    atualizarBotoesBarra();
  }
}

document.getElementById('form').addEventListener('submit', e => {
  e.preventDefault();
  const mensagem = input.value.trim();
  input.value = '';
  enviarMensagem({ texto: mensagem, origemVoz: false });
});
</script>
</body>
</html>
'''
)


def montar_contents(mensagem, historico, audio=None, attachment=None):
    contents = []
    for item in historico[-MAX_HISTORICO:]:
        if not isinstance(item, dict):
            continue
        role = item.get("role")
        texto = str(item.get("text", ""))[:MAX_CARACTERES].strip()
        if role in ("user", "model") and texto:
            contents.append(types.Content(role=role, parts=[types.Part(text=texto)]))

    partes_atuais = []
    if attachment and attachment.get("data") and attachment.get("mime_type"):
        raw_bytes = base64.b64decode(attachment["data"])
        partes_atuais.append(
            types.Part.from_bytes(data=raw_bytes, mime_type=attachment["mime_type"])
        )

    if audio and audio.get("data") and audio.get("mime_type"):
        audio_bytes = base64.b64decode(audio["data"])
        partes_atuais.append(
            types.Part.from_bytes(data=audio_bytes, mime_type=audio["mime_type"])
        )
        if not mensagem:
            mensagem = "Ouça o áudio enviado pelo usuário e responda diretamente à solicitação."

    if mensagem:
        partes_atuais.append(types.Part(text=mensagem))

    contents.append(types.Content(role="user", parts=partes_atuais))
    return contents


def chamar_gemini(contents, system_instruction):
    r = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=contents,
        config=types.GenerateContentConfig(system_instruction=system_instruction),
    )
    return (r.text or "").strip() or "O modelo não devolveu resposta. Tente reformular."


def selecionar_agente(mensagem, audio=None, attachment=None):
    partes = []
    if attachment and attachment.get("data") and attachment.get("mime_type"):
        partes.append(types.Part.from_bytes(data=base64.b64decode(attachment["data"]), mime_type=attachment["mime_type"]))
    if audio and audio.get("data") and audio.get("mime_type"):
        partes.append(types.Part.from_bytes(data=base64.b64decode(audio["data"]), mime_type=audio["mime_type"]))
    texto_roteador = mensagem if mensagem else "Analise o áudio ou documento anexado e escolha o especialista ideal."
    partes.append(types.Part(text=texto_roteador))

    conteudo_roteador = [types.Content(role="user", parts=partes)]
    escolhido = chamar_gemini(conteudo_roteador, ROTEADOR_SYSTEM_PROMPT).replace("**", "").strip(" .\"'")
    if escolhido not in AGENTES:
        return "Godzilla"
    return escolhido


@app.route("/", methods=["GET", "HEAD"])
def index():
    return CHAT_HTML


@app.route("/chat", methods=["POST"])
@limiter.limit("8/minute;150/day")
def chat():
    data = request.get_json(silent=True) or {}
    mensagem = str(data.get("text", "")).strip()
    modo_selecao = str(data.get("agent", "auto")).strip()
    historico = data.get("history", [])
    audio = data.get("audio")
    attachment = data.get("attachment")

    if not mensagem and not audio and not attachment:
        return jsonify({"error": "Nenhum texto, áudio ou arquivo fornecido."}), 400
    if len(mensagem) > MAX_CARACTERES:
        return jsonify({"error": f"Mensagem excede o limite de {MAX_CARACTERES} caracteres."}), 400
    if not isinstance(historico, list):
        historico = []

    try:
        if modo_selecao == "auto":
            agente_alvo = selecionar_agente(mensagem, audio=audio, attachment=attachment)
        else:
            agente_alvo = modo_selecao if modo_selecao in AGENTES else "Godzilla"

        instrucao_final = AGENTES[agente_alvo]
        conteudo = montar_contents(mensagem, historico, audio=audio, attachment=attachment)
        resposta_agente = chamar_gemini(conteudo, instrucao_final)

        prefixo = f"[{agente_alvo.upper()}]:\n" if modo_selecao == "auto" else ""
        return jsonify({"agent": agente_alvo, "reply": prefixo + resposta_agente})

    except Exception as e:
        app.logger.exception("Erro no processamento da API")
        msg_erro = str(e) if MOSTRAR_ERRO else "Erro interno ao consultar o modelo."
        return jsonify({"error": msg_erro}), 500


@app.errorhandler(429)
def limite_excedido(e):
    return jsonify({"error": "Muitas mensagens. Aguarde um minuto e tente de novo."}), 429


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
