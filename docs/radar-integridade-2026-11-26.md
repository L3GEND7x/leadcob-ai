# Radar — integridade da captura PNCP e operação diária

Em 26/11/2026, o serviço Railway leadcob-pncp está sem cron, sem réplica em execução e usa um deploy de 12/11. Não comprova atualização diária. A correção em branch independente trata três defeitos reproduzíveis: JSON malformado contado como vazio válido, volume lido arredondado para páginas de 50 e limite de páginas reportado como captura completa.

O coletor agora rejeita páginas inválidas, aceita ausência HTTP 204/404 como consulta vazia válida, usa a data da execução informada e conta linhas realmente lidas. Paginação incompleta/limitada emite coverage_limited e resulta em status partial na API. Confirmação oficial precisa corresponder ao número de controle e conter objeto. O job termina com código 2 em captura parcial, 1 em falha, 0 somente quando completa dentro das modalidades consultadas. Isso não equivale à cobertura de todas as modalidades do PNCP ou de outras fontes do Radar.

Diagnóstico sem gravação: `python -m app.jobs.capture_pncp --probe --days 1 --max-pages 1`. Sem --probe, mantém execução produtiva existente e exige schema correto. Não executar o modo produtivo sem autorização para captura.

Proposta operacional, ainda não ativada: reutilizar leadcob-pncp, fixar SHA aprovado com CI verde, usar `python -m app.jobs.capture_pncp --days 2 --max-pages 5`, cron `15 12 * * *` (08h15 Manaus), restart NEVER, uma réplica e conexão privada existente. Até 30 páginas iniciais (6 modalidades × 5), até quatro tentativas por requisição. Falhas e cobertura parcial precisam revisão; não ampliar páginas para esconder status parcial. Homologar primeira execução e a próxima ocorrência agendada, com CaptureRun, horários, volume e amostra de fontes.

Em 30/11/2026, após autorização do proprietário, o cron foi ativado no SHA
`f61ad82176239bd25b309be246173b2c10dc81a7`. A primeira execução real (#11)
leu 848 de 1.937 publicações em 19 páginas e terminou `partial`: três modalidades
atingiram o limite de cinco páginas. O Railway expôs corretamente o código 2
como `CRASHED`; não houve oportunidade nova nem alegação de cobertura integral.
A correção posterior troca o limite isolado por modalidade por orçamento global
de 60 páginas, preserva o status parcial quando o orçamento não basta e sempre
lê primeiro a página mais recente das seis modalidades. O teto corresponde ao
dimensionamento autorizado de até dez minutos por execução; não libera cargas
nacionais de CNPJ nem qualquer API paga.

Em 01/12/2026, a ocorrência agendada iniciou às 08h20 de Manaus e ainda estava
ativa quando o deploy aprovado a encerrou às 08h33. A execução manual seguinte,
já com o orçamento global de páginas, também ultrapassou a janela estimada sem
emitir resultado intermediário. O diagnóstico mostrou que quatro tentativas de
30 segundos e os respectivos backoffs podiam exceder o dimensionamento mesmo
com o teto de páginas.

A correção seguinte adiciona orçamento total de 540 segundos. O tempo restante
limita cada requisição e impede nova retentativa quando o backoff ultrapassaria
o prazo. O resultado permanece `partial` e não zero em caso de esgotamento. Uma
captura ativa bloqueia sobreposição com HTTP 409; registro `running` mais antigo
que o orçamento acrescido de dois minutos é encerrado como falha antes de um
novo ciclo. O limite deixa um minuto da janela de dez minutos para inicialização,
persistência e encerramento do contêiner.

O cron ativado continua em `15 12 * * *` (08h15 de Manaus). Não houve API paga,
mensagem comercial ou carga nacional de CNPJ. O ensaio remoto `--probe` continua
sendo diagnóstico, não homologação do job produtivo.

Em 07/12/2026, a execução agendada voltou a encerrar `partial` com o código
sanitizado `remote_protocol_error`, depois de um ciclo `completed` em 06/12.
O cliente HTTP reutilizava conexões persistentes embora o próprio índice do PNCP
as encerre de forma intermitente. A correção desativa keep-alive e envia
`Connection: close`, garantindo socket novo por tentativa sem aumentar o número
de tentativas, retirar o backoff ou mascarar falha como sucesso. A homologação do
Radar exige uma nova execução produtiva e pelo menos o próximo ciclo agendado.
