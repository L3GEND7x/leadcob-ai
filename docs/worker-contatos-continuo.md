# Worker contínuo de contatos

Após homologar a fila, migrar o banco e validar recursos, executar um único processo dedicado no mesmo ambiente backend:

```sh
python -m app.jobs.discover_contacts --continuous --idle-seconds 15 --interval-seconds 2
```

O processo utiliza o banco configurado no ambiente, consulta somente itens existentes na fila e espera 15 segundos quando não há trabalho. Entre tentativas, aguarda 2 segundos por padrão. SIGTERM e SIGINT solicitam encerramento depois da tentativa corrente; interrupção forçada continua sujeita à recuperação de lease.

Não iniciar várias réplicas nesta primeira fase: os mecanismos existentes não garantem exatamente uma execução em caso de interrupção entre a coleta e a conclusão do item. Falhas de infraestrutura são registradas sem expor detalhes de credenciais e o loop espera antes de tentar novamente.

Para Railway: configurar um serviço separado com as mesmas variáveis de conexão, aplicar as migrações previamente e usar o comando acima como start command a partir do diretório backend. Conferir a política de reinício, logs, consumo e limites de rede. Não compartilhar segredos no repositório. Esta entrega não cria nem ativa o serviço Railway.

A fila precisa de alimentação explícita. Nenhum contato é enviado automaticamente. Antes de processar dezenas de milhares de empresas, validar uma amostra real, cobertura, custos e carga de rede.

## Execução agendada e limitada

Para uma primeira automação, prefira uma execução cron limitada em vez do processo contínuo:

```sh
python -m app.jobs.discover_contacts --scheduled --max-items 3
```

O modo agendado nunca aceita mais de 20 tentativas por execução, exige
`CONTACT_DISCOVERY_WORKER_ENABLED=true` e não cria empresas nem alimenta a fila.
Ele processa somente empresas que o proprietário colocou previamente na fila,
mantém os contatos como `a_verificar` e não envia mensagens. O resultado JSON
contém apenas contagens agregadas. Fila vazia termina com sucesso (`idle`);
worker desativado termina com código 1; tentativa reencaminhada ou falha terminal
termina como `partial` e código 2, para o Railway não ocultar a ocorrência.

O serviço `leadcob-import-am` está ocioso após a carga inicial e pode ser
reconfigurado de forma reversível para este cron, evitando criar outro serviço.
Não aplicar essa troca antes de conferir a fila com `--probe`, aprovar a agenda e
o pequeno consumo incremental, e preservar o comando anterior para futuras
cargas territoriais.

Com os preços publicados pela Railway em dezembro de 2026, um teto conservador
de 1 vCPU e 0,5 GB por três minutos diários representa aproximadamente US$ 0,052
por mês de CPU e memória, além de egress. É um limite superior de dimensionamento,
não uma medição: a homologação deve registrar duração, CPU, memória e tráfego do
primeiro ciclo para substituir a estimativa pelo custo observado.
