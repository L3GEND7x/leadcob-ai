# Changelog

## Não lançado

- Segurança: remove todos os handlers JavaScript inline do painel e restringe `script-src` da CSP a recursos do próprio domínio, preservando os estilos inline existentes.

- Radar: o cron alterna diariamente dois grupos de cinco termos do PNCP, reduzindo a rajada que passa a ser recusada depois da sexta consulta e preservando todos os dez termos em uma janela de 48 horas.

- Radar: renova integralmente o cliente HTTP após falha de transporte do PNCP e aumenta o intervalo entre consultas do índice para três segundos, preservando backoff e limite total.

- Radar: deixa de reutilizar conexões HTTP que o índice do PNCP encerra de forma intermitente; cada tentativa abre um socket novo e mantém o backoff e o limite total existentes.

- Enriquecimento: adiciona modo cron limitado e opt-in para processar somente filas criadas pelo proprietário, com resultado agregado, códigos de falha visíveis e teto de 20 tentativas; não cria empresas nem envia mensagens.

- Dependências: atualiza o FastAPI para 0.165.2, que corrige a incompatibilidade do logging nativo com OpenTelemetry 1.46 que derrubava requisições e a suíte em instalações novas.

- Operação: o diagnóstico sanitizado do Radar diferencia protocolo remoto, conexão, leitura, escrita, pool e timeout sem publicar a mensagem original.

- Operação: o healthcheck público informa o estado e as contagens da última execução do Radar, com códigos de diagnóstico de lista fechada; mensagens brutas, CNPJs, contatos, termos e URLs não são publicados.

- Radar: a rotina diária passa a priorizar a busca textual nacional do PNCP, limitada a duas páginas por termo e ao mesmo teto total de nove minutos; a varredura ampla permanece como contingência quando a busca não lê nenhuma página, usando apenas o tempo ainda disponível.

- Radar: limita a varredura do PNCP também por duração total (nove minutos por padrão), encerra retentativas dentro desse teto, impede uma segunda captura enquanto outra está ativa e fecha registros antigos deixados como `running` por interrupção do contêiner.

- Radar: a varredura diária do PNCP passa a usar orçamento global auditável de até 60 páginas, lendo primeiro todas as modalidades e avançando em rodadas; a execução continua parcial e falha visivelmente quando o volume excede o orçamento ou uma fonte não responde.

- Radar: o filtro `Somente freelance` deixa de classificar vagas CLT que apenas exigem autonomia ou gestão autônoma; trabalho autônomo só é reconhecido quando o anúncio usa contexto explícito de contratação, regime ou prestação profissional.

- Operação: adiciona ensaio autenticado e limitado do piloto institucional, com prévia padrão, SHA exato, atualização cadastral, fila de até cinco CNPJs, um processamento por empresa e relatório agregado sem expor contatos; sem mensagens, API paga ou agendamento.

- Operação: o smoke externo repete uma única vez erros transitórios de transporte, nunca respostas HTTP, e registra a quantidade de tentativas sem expor detalhes internos da exceção.

- Segurança: normaliza `APP_ENV` ao proteger e expirar o cookie da sessão comercial, preservando `Secure`, `HttpOnly`, `SameSite=Strict` e o caminho restrito em todas as grafias válidas de produção.

- Interface: remove a entrada e o fluxo de IA também do workspace comercial; o backend permanece desligado e sem chamadas ao provedor.

- LGPD: retenção configurável de contatos institucionais inválidos ou vinculados a empresas suprimidas, desativada por padrão, com prévia obrigatória, lote limitado, cursor de continuação e auditoria sem registrar o valor do contato.



- Enriquecimento: diagnóstico seguro por motivo de indisponibilidade (HTTP, robots.txt, transporte, redirecionamento e limites), registrado na fila e no ensaio externo sem revelar corpo de resposta ou credenciais.



- Enriquecimento: importação de até cinco sites institucionais pesquisados com conciliação exata por CNPJ, prévia sem gravação e criação de fila após revisão explícita; sem coleta automática.

- Coleta institucional: respeita robots.txt também antes de seguir redirecionamentos no site, sem acessar páginas proibidas.





- Corrige erro na central de enriquecimento quando existem oportunidades: a verificação do sinal não sobrescreve a contagem de CNPJs com contatos verificados.

- Enriquecimento: prioriza empresas sem canal com sinais de fonte formal, incluindo sinais a confirmar, e permite registrar site institucional revisado com fonte e evidência antes de criar a fila. Sem coleta ou mensagens automáticas.

- Fontes de dados: diferencia validação histórica, coleta concluída, parcial, em andamento e falha; mostra o último lote por família, horário e contagens. Falha ao consultar o histórico não é exibida como ausência de captações.
- **Segurança do login atrás do proxy (P1)**: com `TRUSTED_PROXY_CIDRS` (ex.: `100.64.0.0/10` na Railway), o limite de
  tentativas do painel e das contas comerciais usa o `X-Real-IP` do visitante, e não o endereço do proxy, que muda a cada
  requisição. Desligado por padrão; procedimento de ativação e teste em `docs/operacao-railway.md`.
- Acessibilidade: o campo de data de cada tarefa na Agenda ganhou nome acessível (axe-core apontava 2 campos sem rótulo).
- **Encontrar empresas (P1)**: ordenado por pontuação, o total exibido passou a ser o real do filtro. Antes, a busca
  mostrava "de 3.000" mesmo com mais empresas na base, porque só as 3.000 de maior capital social são pontuadas por vez.
  A resposta traz `total` (real), `scored` e `partial`; o paginador mostra os dois números e a nota explica o limite.

- Assinaturas comerciais administrativas por organização, vigência, cancelamento e consulta privada. Migração inclui catálogo inicial inativo: Essential R$ 27, Professional R$ 117 e Enterprise R$ 397. Sem cobrança automática ou bloqueio por assinatura nesta etapa.
- Catálogo administrativo de planos versionados em BRL, preços em centavos e limites configuráveis. Nenhum plano ou cobrança criado automaticamente; aplicação de limites depende da assinatura.
- Central de enriquecimento: cobertura por canal, UF e município, com contagens distintas de registros elegíveis e separação de contatos verificados.
- Central visual de enriquecimento em `/owner/discovery`: criação de lotes, histórico, progresso real e detalhes por empresa. Worker ainda requer execução explícita.
- Fila persistente de pesquisa institucional por empresa, até 1.000 IDs por lote, progresso consultável, três tentativas e recuperação de itens interrompidos. Worker CLI requer execução explícita; nenhuma mensagem automática.
- Enriquecimento institucional manual em lotes de até cinco empresas no painel do proprietário, com supressão, fontes e resultados individuais; contatos permanecem a verificar.
- Painel proprietário em `/owner/commercial` para cadastro de organizações, usuários e suspensão, integrado às APIs reais.
- Proprietário pode provisionar organizações e usuários comerciais pela API protegida, listar membros e suspender organizações com revogação de sessões.
- API comercial experimental inclui contatos institucionais, supressões e preferências privadas; fontes declaradas continuam a verificar.
- API experimental de ambiente comercial: leads, agenda e carteiras privadas com autorização por organização, origem e CSRF nas gravações. Valores decimais retornados como texto; flag comercial continua desativada por padrão.
- API experimental de login comercial desativada por padrão (`COMMERCIAL_AUTH_ENABLED=false`); cookie separado do proprietário, origem obrigatória e tentativas limitadas. Ainda não liberar clientes.
- Base interna de identidade comercial: organizações, usuários, vínculos com papéis e sessões separadas. Acesso de clientes permanece desabilitado até o isolamento do domínio legado.
- Login: contador por conta informada e origem de conexão; tentativas em nome de outra conta não bloqueiam o proprietário. Proteção de borda ainda necessária.
- Corrige eventos duplicados e respostas fora de ordem na busca de oportunidades.
- **Contatos**: pesquisa pública usa termos naturais, páginas de secretarias/licitações entram na descoberta, caixas funcionais públicas são aceitas e falhas externas são explicitadas. Mapa respeita supressão.
- **Navegação comercial**: Assistente LeadCob é retirado da interface e deixa de carregar no navegador; menu passa a priorizar Operação diária → Prospecção → Relacionamento → Resultados.
- **Filtro de vagas**: Sinais/Vagas ganha pesquisa por palavras-chave em título, descrição e evidência, além da opção `Somente freelance`; múltiplas palavras são cumulativas e vagas freelance recebem identificação visual.
- **Inteligência do dia — fonte e contato**: cada card passa a mostrar botão explícito para abrir a fonte original, mapa de contato, contactabilidade, canais institucionais, setores/cargos sugeridos e ação para buscar contatos agora.
- **Mapa de contato**: leads passam a exibir contactabilidade 0–100, canais institucionais priorizados, setores/cargos sugeridos e enriquecimento sob demanda de site/canais com origem rastreável; sem contatos pessoais e sem envio automático.
- **Querido Diário**: coletor e endpoint de captação preparados para busca por código IBGE e palavra-chave; achados aderentes entram no CRM como sinais a confirmar, com `CaptureRun` e deduplicação. A fonte permanece Planejada até uma coleta real ser validada.
- **Cadência de follow-up**: configuração recebe uma sequência de dias (padrão 3, 7 e 14); o primeiro contato cria tarefas na Agenda e tarefas abertas são encerradas automaticamente quando a empresa responde ou entra em supressão/opt-out.
- **Acessibilidade (WCAG 2.2 AA)**: auditoria com axe-core no app rodando apontava 188 textos com contraste baixo
  (cor `--faint` 3,4–3,8:1) e 8 seletores sem nome acessível. Cor ajustada para 4,7–5,5:1 nos fundos usados e
  `aria-label` em seletores e campos sem rótulo. Depois da correção: nenhuma violação A/AA nas 16 telas e no login.
- Inicialização do servidor usa `lifespan` (o `@app.on_event`, obsoleto no FastAPI, saiu). Ícone do painel na aba do
  navegador (`/favicon.ico` público), sem o 404 que aparecia no log de produção.
- Radar: a mensagem "sem dados do DataJud" não mostra mais o endereço técnico da API. Manual atualizado para a 0.5.3
  (Agenda, Assistente e canais de contato do site oficial). Revisão de produção atualizada com a auditoria de 12/11.
- **Segurança (cabeçalhos)**: `Content-Security-Policy` bloqueia scripts e envio de dados para outros domínios, `<object>`,
  `<base>`, formulários externos e o painel dentro de outro site. `Permissions-Policy` desliga câmera, microfone,
  localização e pagamento. `Strict-Transport-Security` (HSTS) é enviado em produção.
- **Segurança (dependências)**: FastAPI 0.115.12 → 0.162.5, que traz Starlette 1.10.0. A versão anterior do Starlette
  (0.46.2) tinha avisos de segurança públicos, entre eles negação de serviço por cabeçalho `Range` em arquivos estáticos e
  falta de validação do cabeçalho `Host`. `pip-audit`: nenhuma vulnerabilidade conhecida no conjunto novo.
- Pesquisa de domínio oferece busca pública quando o provedor automático não está configurado, com instrução para confirmar o site e coletar seus canais.
- Contatos: coleta de links de telefone, WhatsApp e redes corporativas no site cadastrado, filtros por UF/cidade, contagem de empresas por canal e botões de contato.
- **Diagnóstico do assistente**: registra o tipo seguro da falha da API junto com o código, quando disponível,
  e reconhece saldo de créditos esgotado. Não grava mensagem bruta nem chave.
- **Assistente**: após uma falha da API, a tela informa que a resposta falhou e pede conferência do histórico;
  deixa de mostrar “Resposta salva” para solicitações sem resposta da IA.
- **Segurança do login**: trocar `ADMIN_PASSWORD_HASH` (ou `ADMIN_USERNAME`) encerra as sessões abertas antes da troca
  (antes elas continuavam válidas por até 8 horas). `scripts/gerar_hash_senha.py` gera o hash só com Python 3, sem exibir
  a senha. Procedimento de troca em `docs/operacao-railway.md`.
- **Ensaio de restauração** (issue #31): modo `BACKUP_MODE=restore-drill` da imagem de backup restaura o snapshot mais
  recente em um banco PostgreSQL isolado e lista as linhas por tabela. Recusa destino igual à produção, banco não vazio
  e ausência de confirmação. Procedimento em `docs/operacao-railway.md`; registro em `docs/ensaio-restauracao.md`.
- **Backup Railway** (issue #31): o serviço de backup confere as credenciais antes do dump e para com mensagem
  clara (nome da variável, tamanho e tipo de problema, nunca o valor) se houver quebra de linha, caractere de
  controle, espaço, rótulo, token de sessão ou destino sem bucket. Registra as 4 etapas e o snapshot mais recente.
- Implantação Railway opcional: conexão PostgreSQL gerenciada, porta dinâmica e serviço diário de backup
  verificado e criptografado na Backblaze; mantém o Compose da VPS.
- Backup externo opcional: serviço Restic envia dumps locais verificados para armazenamento S3 compatível
  com criptografia, recusa dumps vencidos e verifica o repositório após cada envio.
- **Banco em produção** (issue #19): Alembic cria e versiona o esquema PostgreSQL antes de iniciar o painel;
  inicialização recusa versão ausente ou divergente. SQLite local mantém atualização legada.
- **Relatórios** (issue #18): tela e `GET /api/reports/summary` (`dias`, ou `inicio`/`fim`) com atividade, empresas
  contatadas, conversão (contato → resposta → reunião → proposta → contrato), entradas no funil, motivos de perda,
  sinais novos por fonte, empresas novas e tarefas. Exportação em `GET /api/reports/summary.csv`. Só contagens do que
  está registrado; sem projeções. Página publicada com os últimos 7 e 30 dias.
- Auditoria do CRM passa a registrar a hora original das ações reaplicadas na página publicada.

## Operação online — 10/11/2026
- Backup PostgreSQL agora só aparece com nome definitivo depois de `pg_dump` e `pg_restore --list` concluídos;
  uma falha preserva dumps anteriores e gera nova tentativa em uma hora.
- Teste em contêiner restaura um dump em banco separado e confere um registro criado pelo painel.
- A cópia criptografada fora da VPS continua pendente de provedor e credenciais próprios.

## 0.5.3 — 10/11/2026
- **Contatos institucionais na ficha**: lista com origem e status, confirmar/marcar inválido, cadastro manual com fonte
  obrigatória, link para pesquisar o site oficial (a confirmação é sua).
- **Busca de e-mails no site oficial** (`POST /api/contacts/discover/{id}`): lê só o site cadastrado na ficha e até 3
  páginas de contato do mesmo domínio, respeita robots.txt e guarda só caixas institucionais do próprio domínio
  (contato@, financeiro@...). E-mails de pessoas e de outros domínios são descartados. Tudo entra "a verificar".
- **Base do AM na página publicada**: `--seed-db` no gerador da página inclui empresas importadas da Receita.
- Página publicada com fichas completas para as 600 mais bem pontuadas e abordagens prontas para as 300 primeiras.

## 0.5.2 — 10/11/2026
### Etapa 2 (início) e integração da 0.5.1
- **Aba Contatos empresariais** (pacote 0.5.1, revisado e aprovado): canais institucionais por empresa, com origem, data,
  verificação e deduplicação; sincroniza só site e e-mail já presentes nas fichas; respeita a lista de supressão.
- **Identidade violeta** (decisão da usuária): preto profundo, violeta, branco e grafite em toda a interface; foco visível.
- **Gerador de abordagens** (`GET /api/companies/{id}/approach`): e-mail, WhatsApp, roteiro de ligação com objeções e
  7 follow-ups a partir dos fatos da ficha; hipóteses de setor marcadas; opt-out em todo texto; nunca afirma inadimplência;
  bloqueado para empresas suprimidas e concorrentes; para editais, só checklist (comunicação pelo edital).
- **Inteligência de cobrança** (`/api/portfolios`): importação de carteira (CSV) de cliente contratante, separada da
  prospecção; faixas A vencer, 1–7, 8–30, 31–60, 61–90, 91–180 e >180 dias com estratégia sugerida por faixa.
  Colunas com dados do devedor (nome, CPF, contatos, endereço) são descartadas na importação.
- **Laboratório de negociação** (`POST /api/negotiation/simulate`): correção, multa, juros (simples ou compostos),
  desconto, entrada e parcelamento (Price) só com premissas informadas pelo usuário; memória de cálculo.
- **Biblioteca de scripts** (`GET /api/scripts`, `config/scripts.json`): 14 modelos por categoria, com cuidados.
- Configurações: nome, empresa e contato para a assinatura das abordagens.
- Correção: a evidência da Inteligência do dia e a do gerador usam o mesmo sinal (mais forte e mais recente).

## 0.5.0 — 09/11/2026
### Etapa 1 do plano de evolução: operação diária, prospecção, qualificação e CRM
- **Central de comando** (`/api/command-center`): indicadores do dia, funil de 13 etapas, quem precisa de
  abordagem, follow-ups atrasados, maior pontuação, novos sinais, sinais recentes e tarefas.
- **Inteligência do dia** (`/api/daily-intelligence`): 5 empresas por regras explicáveis, com evidência,
  serviço sugerido, texto de abertura, canal, próxima ação e separação entre fatos, indícios e hipóteses.
- **Prospecção nacional** (`/api/companies/search`): filtros por região, UF, município, CNAE (principal e
  secundários), perfil, tipo de inadimplência, porte, situação, capital, anos de atividade, etapa, faixa e sinal.
- **Lead score explicável** (0–100, `docs/lead-score.md`): 8 componentes com motivo e natureza (fato,
  indício, hipótese); zerado para concorrentes, suprimidas e cadastros inativos.
- **CRM**: 13 etapas, ficha da empresa, histórico, interações (avançam a etapa), tarefas, próxima atividade,
  valor potencial informado, motivo de perda obrigatório, lista de supressão (opt-out), trava contra contato
  repetido e auditoria. Novas tabelas `interactions`, `tasks`, `suppressions`, `settings`; colunas novas em
  `companies` aplicadas automaticamente em bancos antigos.
- **Interface por módulos** (preto, vermelho escuro, branco e grafite), computador e celular.
- **Fontes** com cinco estados (inclui "Com erro de coleta" pela última captação e "Indisponível").
- **Exportação CSV** só com dados de PJ, sem empresas suprimidas.
- **Página publicada**: ações do CRM gravadas no banco da página (`crm_eventos`) e reaplicadas a cada
  atualização, com a hora original; oportunidades cadastradas na página viram sinais reais no banco.
### Correções
- Os 3 registros fictícios de demonstração não são mais criados em banco vazio (só com `DEMO_SEED=true`)
  e são removidos de bancos existentes, para não aparecerem como empresas reais.
- Perfil derivado do CNAE quando o banco antigo não o tinha (ex.: representantes comerciais).
- Dados embutidos na página publicada escapam `</`, evitando quebra do HTML.

## 0.4.0 — 09/11/2026
### Todos os setores, todos os tipos de inadimplência
- Base de empresas-alvo deixa de filtrar por 8 perfis: **toda empresa ativa de qualquer setor e porte** entra
  (do pequeno varejista ao grande grupo). Os perfis viram rótulos de priorização, com o tipo de inadimplência
  típico de cada setor; toda divisão da CNAE (01–96) tem perfil (teste garante). Excluídas só as divisões 97
  (empregador doméstico) e 99 (organismos internacionais).
- Varejo, construção, veículos, transporte, serviços, setor público, associações etc. passam a ter perfil próprio.
- Empresário individual/MEI (natureza 213-5) fica fora por padrão: na amostra real, 70% das razões sociais
  eram nome + CPF. `--include-individual` inclui com o CPF removido (decisão de base legal do usuário).
- Limite de segurança `--max-records` (padrão 300 mil) para importações grandes: dividir por UF.
### DataJud (CNJ)
- Mapa de inadimplência judicializada por UF: classes de cobrança, tipos de dívida e municípios.
  Não identifica empresas (a API pública não traz partes). Ver `docs/datajud.md`.

## 0.3.1 — 09/11/2026
- Perfil "atacado" passa a usar CNAE 46.2 a 46.9. O grupo 46.1 (representantes comerciais e
  agentes do comércio) saiu: trabalham por comissão e não têm carteira própria. Na primeira
  importação real (15 empresas), eram 4 de 13 do perfil.
- Cada importação reavalia o perfil das empresas já gravadas, de modo que uma mudança de regra
  também limpa registros antigos.
- Painel: porte e capital em linhas separadas na tabela de empresas-alvo.
- Primeira importação real gravada: 15 de 15 razões sociais completadas em 987 s, sendo 846 s
  gastos no arquivo Empresas0 (570 MB) para completar apenas 2 empresas de CNPJ recente.

## 0.3.0 — 09/11/2026
### CNPJ (Receita Federal)
- Consulta individual (BrasilAPI → Minha Receita), validação de CNPJ alfanumérico.
- Importador em lote por HTTP Range direto do compartilhamento da Receita, ou de ZIPs locais.
- Base de empresas-alvo com perfis por CNAE e filtros (perfil, UF, CNAE, porte, capital).
### Vagas
- Conectores Greenhouse e Lever, classificação pelo título, detecção de concorrentes e de vagas encerradas.
### Catálogo de fontes
- `config/sources.json` + `docs/fontes.md` + `GET /api/sources`: integradas, consultadas e planejadas.

### Aproveitamento do pacote v0.3 recebido em 09/11/2026
| Item do pacote | Decisão | Motivo |
|---|---|---|
| Conector Greenhouse/Lever | **Aproveitado e revisado** | Ideia correta (APIs públicas documentadas). Corrigidos com dados reais: filtro por descrição (80% ruído), "analista de crédito" como falso positivo, HTML escapado, falta de paginação no Lever, empresa duplicada por vaga sem CNPJ |
| `JOB_BOARD_SOURCES_JSON` | **Aproveitado** | Mantido compatível, somado ao arquivo `config/job_boards.json` |
| Importação de ZIPs locais | **Aproveitado** (`--local-dir`) | Útil sem internet ou para reprocessar uma competência |
| Catálogo de fontes | **Aproveitado e verificado** | Cada link testado; separado em integradas/consultadas/planejadas; compartilhamento público da Receita confirmado como espelho (mesmos ETags) |
| Exclusão de sócios/QSA | **Já adotado** | Ampliado: também sem e-mail/telefone (dados pessoais na amostra real) |
| `cnpj_import.py` (importar todos os ativos) | Não aproveitado | Gravaria dezenas de milhões de estabelecimentos (inclui filiais e MEIs) sem filtro de perfil; staging SQLite de todas as empresas; natureza e porte como códigos |
| Campos `cnae`, `porte`, `registry_status`, `legal_nature` | Não aproveitados | Já cobertos com mais informação (`cnae_main` + descrição, `company_size` por extenso, natureza por extenso) |
| `pncp.py` da v0.3 | Não aproveitado | Igual ao da v0.2: `tamanhoPagina=100` (HTTP 400 na API real) e sem classificação |
| `backend/leadcob.db` incluído no ZIP | Não aproveitado | Banco não deve ser versionado |

## 0.2.1 — 09/11/2026
- Conector PNCP corrigido e validado com dados reais (ver `docs/pncp-connector.md`).
