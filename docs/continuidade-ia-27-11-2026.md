# Continuidade entre IAs — entrega de 27/11/2026

Fotografia verificada em 25/11/2026. Atualizar a partir de GitHub/Railway antes
de qualquer execução. Objetivo imediato: uso interno seguro pelo proprietário;
liberação comercial multiempresa e cobertura nacional integral têm gates próprios.

## Evidências e estado

- Main: 97ec446204c728ce080fa84723e13e4f8e5a4563 (merge #198).
- Railway leadcob-web: mesmo SHA, SUCCESS às 14:08:36 UTC de 25/11.
  URL: https://leadcob-web-production.up.railway.app.
- PR #198: quatro workflows verdes; 329 testes backend aprovados no merge
  sintético do PR. CI específico do commit final de merge não localizado.
- PR #199: aberto no momento desta fotografia; cinco workflows verdes,
  inclusive homologação externa da revisão #198. Verificar estado antes de agir.
- Backup de 25/11: logs do serviço registram dump conferido e restauração
  temporária bem-sucedida; não implica auditoria de todos os dados de negócio.
- Autenticação real, inventário real de Manaus, captação real, contatos,
  geração de IA, CRM completo, simulador em produção e isolamento comercial
  ainda não homologados pelo proprietário.
- Não declarar carga nacional completa. Importadores/manifesto/preflight
  existem, mas carga nacional e staging escalável não comprovados.
- Stack: FastAPI, SQLAlchemy, Alembic, PostgreSQL, frontend JS, Railway.
- Leia COLABORACAO.md e AGENTS.md. Decisão de merge pertence ao proprietário.

## P0 — prompts de execução

### 1. Release e segurança
Confirme main, PRs e CI; integre somente após autorização. Compare SHA de
produção e versão aprovada. Use release_smoke com --expected-sha, HTTPS e
verificação de rotas privadas. Consulte logs e backup; preserve rollback.
Não trocar configuração de serviços nem expor credenciais. Registre evidência
da revisão exata; falha P0/P1 impede aceite.

### 2. Login e módulos autenticados
Execute app.jobs.final_owner_acceptance com SHA efetivamente implantado;
credenciais digitadas pelo proprietário no terminal (nunca chat ou CI).
Confirme login/logout, sessão, CSRF, desktop/mobile e ausência de acesso anônimo.
Execute app.jobs.production_readonly_preflight apenas no ambiente privado
autorizado. Não simule aprovação de produção. Se não houver acesso, entregue
procedimento seguro e declare bloqueio.

### 3. Central de Comando e pesquisa de CNPJs
Audite indicadores e a fonte de cada métrica; diferencie registros, CNPJs
válidos únicos, empresas ativas, prospects e leads qualificados. Valide Manaus
e filtros UF, região, município, CNAE, porte, palavra-chave, paginação,
supressão, duplicatas, CNPJ alfanumérico e exportação. Teste limites de
pontuação/amostra e desempenho; não declare cobertura nacional sem dados.

### 4. Radar e contatos
Audite /api/opportunities, /api/sources e /api/capture/runs. Diferencie
catálogo histórico, captura recente, parcial, falha e nenhum resultado.
Confirme amostra de URLs reais e datas, fontes PNCP e boards configurados.
Não classifique vagas como prova de inadimplência ou terceirização. Em
contatos, valide e-mail funcional, telefone institucional, site e redes
corporativas com origem, data, status e supressão. Não use dados pessoais,
não invente contatos; revisão e teste de entrega são conceitos distintos.

### 5. LeadCoach
Confirme configuração do modelo, limites de orçamento e chave sem revelar
valores. Com autorização de consumo, teste provider-check, generation-check
e conversa normal com ferramentas; valide erros de quota e indisponibilidade,
histórico, permissões e confirmação humana de ações. Não use dados reais de
terceiros no diagnóstico; nunca habilite envio automático.

### 6. CRM, financeiro e comercial
Teste funil, atividades, histórico, follow-up, supressão e exportação com
dados sintéticos em ambiente isolado. Valide simulador sintético em produção:
R$1000, multa 2%, juros 1% por 30 dias, entrada R$130, três parcelas R$300,
total R$1030 e saldo final zero. Verifique arredondamento, datas e erros.
Crie duas organizações sintéticas em ambiente isolado e teste IDOR, acesso
cruzado por ID, sessão, papéis, exportação, IA e carteiras. Preserve flag
comercial desativada até evidências de isolamento e aceite. Sem cobrança real.

### 7. Gate de entrega
Registre revisão, testes, ambiente, horário, evidências, falhas P0/P1, decisão
e responsável. Atualize docs de aceite com SHA atual, não histórico. Entregue
manual operacional e pendências, sem prometer zero bugs. Separe aceite do
proprietário de liberação SaaS multiempresa.

## P1/P2 — após estabilizar entrega

Prepare staging privado em disco com competência imutável, processamento em
fluxo e checkpoints; dimensione custo e tempo. Reaproveite importadores,
manifesto de 270 células e preflight. Valide amostra AM, backup restaurado,
deduplicação, atualização de situação cadastral, supressão e idempotência.
Depois, expanda por UF com aprovação de recursos; atualizações mensais.
Não iniciar importação maciça nem ativar cron sem autorização.
Calibre pontuação de oportunidade com evidências reais e conversão; preserve
distinção fato/indício/hipótese. Priorize canais institucionais das empresas
com sinais comprováveis, em vez de enriquecimento indiscriminado.

## Como entregar cada etapa

Branch própria, PR pequeno, teste novo para regra nova, CI verde, descrição
de evidências e limitações. Atualizar CHANGELOG se houver comportamento novo
e esta fotografia quando a situação mudar. Nunca declarar implementação
equivalente a homologação, nem aprovação sem logs. Sem commits diretos na main.

## Decisão posterior do proprietário (25/11/2026)

Assistente IA fora da interface e da entrega atual. Esta decisão prevalece sobre as instruções históricas de geração real e de navegação pelo Assistente. Não reintroduzir o menu ou chamar provedor sem autorização. Priorizar contatos reais, Radar, Central, CRM e expansão dimensionada. Backend e histórico preservados.

### Bloqueio de CI após #212

O teste duplicado em backend/browser_tests/test_commercial_browser.py ainda esperava Assistente IA. Branch chatgpt/assistant-removal-browser-regression-213 ajusta a expectativa, sem restaurar o menu. Validar todos os workflows, depois merge pelo proprietário e deploy da revisão aprovada. Próximas prioridades: piloto institucional e diagnóstico de coletas parciais reais.

## Retomada de 26/11/2026 após #220

Consulte `docs/auditoria-retomada-2026-11-26.md`: #222 corrigiu descompressão e passou piloto externo 5/5, merge/implantação autorizados pelo proprietário. Produção fixada em 68d812124bb5fec26687361ee23d99865d8a089d, Railway SUCCESS. #223 trata integridade do Radar; #224 qualificação com origem e duplicatas globais. Nenhum lote produtivo, cron, gasto novo ou liberação comercial autorizado por essa decisão. Os gates de autenticação, piloto e cobertura continuam abertos.


Piloto autorizado pelo proprietário: cinco CNPJs (Ágil, A M Consultoria, Albatroz, Mania Telecom e Converge), sem envio, API paga ou rotina recorrente. Em 26/11 foi criada apenas Ágil, ID 23359, CNPJ 18054044000160, razão social FELIPE LOPES FRANCO LTDA, ainda sem enriquecimento cadastral e sem coleta. Não duplicar. Em 27/11 foram cadastrados e confirmados pela UI os demais: A M Consultoria ID 23360, Albatroz ID 23361, Mania Telecom ID 23362 e Converge ID 23363. Os cinco ainda aguardam atualização cadastral e coleta. A interface não expõe o endpoint existente de atualização cadastral: corrigir antes de liberar a coleta. O piloto e a homologação integral continuam pendentes.

## Continuidade de 30/11/2026

- PR #228 integrado em `85abe78f35690cde4886d857d0b21fbd5d7c38cc`; Railway deployment
  `27cff577-8adb-411b-8a85-266d4dff0768` observado em `SUCCESS`. Smoke anônimo
  no modo real de produção: 29/29 verificações, revisão exata e zero respostas
  5xx na janela observada. Os ativos publicados não contêm o módulo, a rota ou
  a chamada de geração do Assistente IA.
- O workspace comercial continua desativado em produção. A auditoria de código
  encontrou comparação não normalizada de `APP_ENV` no cookie comercial: uma
  grafia válida como `Production` poderia omitir `Secure`. A branch
  `codex/security-subscription-hardening` normaliza o ambiente ao emitir e
  expirar o cookie e adiciona regressão HTTP; 467 testes backend aprovados
  localmente. Este trabalho ainda exige CI, decisão de merge e implantação.
- O Radar recorrente não foi ativado. Branch, commit e cron permanecem apenas
  staged no patch Railway `9049b3af-559c-48e9-bde2-f2aa0418c21b`; não aplicar o
  patch sem autorização separada de custo e operação recorrente.

## Continuidade do piloto em 30/11/2026

- A branch `codex/institutional-pilot-runner` adiciona um executor autenticado
  para o lote já autorizado de até cinco CNPJs. Prévia é o padrão; a execução
  exige SHA implantado exato, senha digitada sem eco, `--execute` e confirmação
  textual. O relatório não expõe os canais localizados.
- O fluxo atualiza o cadastro público, registra somente sites com fonte e
  titularidade revisadas, cria uma fila limitada e processa no máximo uma
  empresa por alvo. Não chama IA ou busca paga, não envia mensagens e não ativa
  cron ou worker recorrente.
- Testes locais desta branch: `472 passed`; quatro regressões específicas cobrem
  manifesto, prévia sem gravação, execução unitária e bloqueio de revisão
  divergente. A execução produtiva segue pendente até existir sessão autenticada
  do proprietário; nenhum CNPJ ou contato foi alterado por esta branch.

## Auditoria do Radar e planos em 30/11/2026

- Produção em `1d84c0bb9026609e48576e8f79a2c07278493306`. O catálogo comercial contém
  Essential R$ 27, Professional R$ 117 e Enterprise R$ 397 com os limites
  esperados, mas os três planos, a autenticação comercial e os entitlements
  continuam inativos; não há cobrança ou assinatura real homologada.
- O último lote PNCP permanece parcial, iniciado em 26/11/2026, e a última
  leitura completa dos boards ocorreu em 16/11/2026. O patch Railway
  `9049b3af-559c-48e9-bde2-f2aa0418c21b` continua staged, aponta para a revisão
  antiga `f4cb749b24459d2c156493be7ac68c49c4526844` e não deve ser aplicado como
  está. Cron recorrente continua sujeito a autorização separada de custo.
- A API produtiva classificou vagas CLT do QuintoAndar como `freelance` porque
  a raiz `autonom` também casava com `autonomia` e `gestão autônoma do tempo`.
  A branch `codex/release-audit-232` restringe o rótulo autônomo a contexto
  explícito de contratação, regime ou prestação profissional e adiciona
  regressão para os dois cenários. Sem alteração de dados ou de produção.

## Continuidade do Radar em 02/12/2026

- Produção e o cron PNCP estão na revisão `3c0881822349f370bf76e7d9f84774bea33d0a5d`.
  Os workflows do merge estão verdes e o serviço web está em `SUCCESS`.
- O cron autorizado (`15 12 * * *`, 08h15 de Manaus) disparou em 02/12, criou a
  15ª execução e encerrou como `CRASHED` após atingir a janela operacional; a
  tabela de oportunidades permaneceu com 16 registros. Isso não homologa o Radar.
- A branch `codex/radar-search-budget-235` troca a rotina agendada para a busca
  textual nacional, mantém o teto total de nove minutos e reserva a varredura
  ampla somente como contingência dentro do tempo restante. Não mascara execução
  parcial como sucesso e não altera mensagens, APIs pagas ou carga empresarial.

## Continuidade do Radar em 03/12/2026

- O PR #235 foi integrado em `4024e066bb6ae07bc1c5ab82ad614a36a2cdaf44`
  após CI verde e implantado com a mesma revisão no serviço web e no cron PNCP.
- Uma execução produtiva controlada, autorizada pelo proprietário, começou às
  13h48 e terminou por volta de 13h51 de Manaus. Criou 2 oportunidades e elevou
  `capture_runs` de 16 para 17, mas encerrou como `CRASHED`; portanto, o Radar
  continua sem homologação.
- A branch `codex/radar-health-diagnostics-236` acrescenta ao healthcheck somente
  estado, horários, contagens e códigos de diagnóstico de lista fechada da última
  coleta PNCP. A mensagem bruta não é publicada. O objetivo é classificar a
  execução já gravada sem repetir carga produtiva; ainda exige CI, decisão de
  merge e implantação antes de servir como evidência operacional.

## Continuidade do Radar em 04/12/2026

- O PR #236 foi integrado em `7a7141944f7574dea170f29beeff217e85014dc7`,
  passou os três workflows de `main` e foi implantado na web e no cron PNCP com
  os dois deployments em `SUCCESS`.
- O healthcheck da execução agendada de 04/12 registrou `partial`, 75 registros
  lidos, 0 criados, 73 descartados e código sanitizado `transport_error`. Logs de
  rede confirmam resolução DNS e tráfego HTTPS com o PNCP, sem bloqueio do banco.
- A branch `codex/radar-transport-diagnostics-237` detalha somente a classe fixa
  do erro de transporte já gravado, sem nova coleta e sem expor mensagem, termo,
  CNPJ ou URL. O próximo ajuste do coletor deve partir desse subtipo comprovado.

## Radar homologado e enriquecimento agendável em 07/12/2026

- O PR #237 foi integrado em `2dba114259694dbc2c3124109015750fc81021a1`
  após quatro workflows verdes. Os três workflows do merge também ficaram verdes,
  e os serviços web e PNCP foram implantados nessa revisão com `SUCCESS`.
- A execução automática de 06/12 (`run_id=20`) encerrou `completed`: 10 páginas,
  85 registros observados, 3 atualizados, 2 oportunidades comprovadas e 132,129
  segundos. O healthcheck atual registra 0 códigos de diagnóstico. Isso homologa
  o agendamento e o processamento técnico do Radar, sem afirmar que houve nova
  oportunidade no dia.
- A branch `codex/enrichment-scheduler-238` adiciona ao worker existente um modo
  cron opt-in, limitado a 20 tentativas e com padrão operacional de 3. Ele só
  consome filas criadas pelo proprietário, publica contagens agregadas, falha de
  forma visível quando há reencaminhamento e nunca envia abordagem. A ativação
  produtiva continua separada até conferir a fila e aprovar o pequeno consumo.

## Falha recorrente do Radar em 09/12/2026

- Os PRs #239 e #240 foram integrados e implantados após CI verde. As revisões
  deixaram de reutilizar sockets e passaram a renovar o cliente após falhas de
  transporte, mas os ensaios produtivos `run_id=24` e `run_id=25` continuaram
  `partial`, com `remote_protocol_error`/`transport_error`.
- O segundo ensaio leu seis páginas antes da recusa e terminou com 87 registros,
  três atualizações e duas oportunidades comprovadas. Isso demonstra que o
  problema ocorre após a sequência de consultas, não no banco ou no primeiro acesso.
- A branch `codex/pncp-term-sharding-241` alterna dois grupos de cinco termos no
  cron. A cobertura completa passa a ser de 48 horas; falhas continuam visíveis.
  A mudança exige CI, decisão do proprietário, implantação e novo ensaio real.

## Continuidade do Radar e segurança em 11/12/2026

- O PR #241 foi integrado e implantado na revisão
  `ee3457d15fe77ac9f5206362e335ecb4d60be4ce`. O cron executou os dois grupos
  alternados, mas ambos continuaram parciais: o `run_id=27` (grupo 0) leu três
  páginas, atualizou dois registros e comprovou uma oportunidade; o `run_id=28`
  (grupo 1) leu três páginas, atualizou um registro e comprovou uma oportunidade.
  A segunda execução levou 69,072 segundos. Como o job retorna erro quando a
  cobertura é parcial, o deployment de 11/12 encerrou como `CRASHED`, sem ocultar
  a falha. Isso não homologa estabilidade nem cobertura de 48 horas do Radar.
- A branch `codex/lgpd-security-finalization-242` remove os atributos de evento
  JavaScript restantes da interface e restringe `script-src` da CSP a `'self'`.
  A exceção de estilo inline permanece por compatibilidade. Essa mudança não
  ativa coleta, enriquecimento, importação, assinatura ou envio comercial e só
  poderá ser integrada após a suíte completa, os workflows do PR e autorização
  do proprietário.

