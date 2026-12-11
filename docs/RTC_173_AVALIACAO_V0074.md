# CFiscal | Avaliação isolada da Calculadora RTC 1.7.3

Data da análise: 11/12/2026. **Decisão: NÃO alterar pins ainda.** Nenhum banco operacional foi consultado.

## Proveniência das versões

| Componente | Pin em develop | HEAD oficial observado | Estado |
|---|---|---|---|
| Regime Regular | `f1eebd7ce3157423b1a6aaca7dc1d6c3395452c4` (1.7.2) | `0d4b073da96db8d015e50736d1552bbc7623224e` (1.7.3, 26/11) | 4 commits à frente |
| Simples Nacional | `a926d5a76095ac0295a6612a9a54db7ffead2396` (1.0.2) | igual | sem alteração |
| DANFSe | `8d79e6b2f7fad6375340afcb51c85ed370c64a14` (1.0.0) | igual | sem alteração |

Fonte: repositórios oficiais da organização ReceitaFederal no GitHub. Comparação Regular f1eebd7..0d4b073.

## Diferença real no Regular

Arquivos alterados: `CHANGELOG.md`, novo `flyway/sql/manutencao/V0074__ajustes_vigencia_cindop.sql`, `pom.xml` (versão 1.7.3), exclusão de `ArredondamentoUtils.java` do pacote antigo e de `CaptchaException.java`.

**V0074** altera apenas as fronteiras de vigência de `CLASSIF_NBS_INDOP_LC` e `INDICADOR_OPERACAO_IBS_CBS`, com `WHERE` restrito às datas antigas:
- fim `2026-11-30` → `2026-12-06`;
- início `2026-12-01` → `2026-12-07`.

Na base sintética, a mudança por referência é:

| Data de referência | Antes V0074 | Depois V0074 |
|---|---|---|
| 30/11/2026 | registro anterior | registro anterior |
| 01/12/2026 | registro seguinte | registro anterior |
| 06/12/2026 | registro seguinte | registro anterior |
| 07/12/2026 | registro seguinte | registro seguinte |
| 01/01/2027 | registro seguinte | registro seguinte |

O SQL não altera diretamente fórmulas numéricas, schema da resposta JSON nem rotas HTTP; **pode mudar** qual indicador/classificação o serviço reconhece para operações do período alterado. **Não foi demonstrada** diferença de imposto calculado, pois não houve execução dos motores Java nem consulta a bancos oficiais completos.

## Regressão efetivamente executada

Com Python 3.13 e `sqlite3` em memória, foi executada a reprodução do SQL V0074 com três linhas sintéticas por tabela:
- teste de seleção por datas antes/depois nos dois catálogos;
- preservação de linhas não relacionadas;
- registro `V0074` em `VERSAO_BASE_DADO`;
- contagem de duas linhas modificadas por tabela.

Resultado observado: **4 testes, 4 aprovados, 0 falhas** (suite sintética isolada). Arquivo de regressão incluído nesta branch: `tests/test_rtc_v0074.py`.

## Testes ainda NÃO executados

- `mvnw clean test` Regular 1.7.2 e 1.7.3 com duas bases SQLite novas e segregadas;
- bootstrap do Simples 1.0.2 com Flyway Regular 1.7.2 versus Regular 1.7.3;
- cálculo e comparação dos vetores 101 e 102 no Regular, vetor 201 no Simples, erros por item e estados `CALCULO_SIMULADO`;
- contrato HTTP (rota `/api/calculadora/observabilidade/regime-geral`, rota Simples `/api/calculadora/observabilidade/simples-nacional`, e `/api/danfse` com documento sintético completo válido);
- fronteiras 30/11, 01/12, 06/12 e 07/12 nos cálculos reais;
- testes de Flyway em instalação nova, reinício, e clone com pasta `flyway` já existente.

**Bloqueio concreto do ambiente disponível:** Java 21 instalado, enquanto o Regular 1.7.3 usa Java 25. A tentativa de acesso GitHub por `git ls-remote` no contêiner de teste falhou por resolução DNS; somente leitura dos repositórios oficiais via GitHub conectado foi possível. Portanto, não houve ambiente para construir dois bancos Flyway completos e executar a regressão Java/HTTP. Não afirmar equivalência calculada com base apenas nos testes de SQL.

## Dependência de bootstrap e risco relevante

O `motores.py` faz `shutil.copytree(checkout("regular")/"flyway", folder/"flyway")` **apenas quando** a pasta Flyway do Simples ainda não existe. Em instalação reutilizada a cópia antiga pode persistir; alterar só `PROJECTS["regular"]` não migra automaticamente o Simples e pode causar divergência temporal entre os bancos. O Regular também valida o SHA de checkout e exige cópia limpa para testar outro pin.

Não atualizar os pins até executar em sandbox Java 25 os dois bootstraps limpos, documentar o mecanismo de reconciliação/migração da base do Simples e aprovar comparativos de resultados/contratos HTTP.

## Sequência mínima de liberação técnica

1. Preparar ambiente **isolado** Java 25 e os três serviços com dados apenas sintéticos; inicializar bases novas separadas por pin.
2. Executar `python3 -m unittest discover -s tests -p "test_rtc_v0074.py" -v`.
3. Rodar regressões oficiais de Regular 1.7.2 e 1.7.3; comparar vigências, valores, campos e status por cenário, inclusive 01/12 a 06/12.
4. Rodar Simples 1.0.2 em instalações separadas, com bases Flyway correspondentes às duas revisões do Regular; comparar NFS-e 201 e testes de inicialização/reinicialização.
5. Executar contrato HTTP dos motores e DANFSe, confirmando que o adaptador CFiscal aceita ambos.
6. Apenas se tudo passar, atualizar o pin do Regular em `motores.py`, `INTEGRACOES.md` e referências dos testes, em commit separado, mantendo os outros pins. Se falhar, manter atual e registrar causa.

**Invariantes comerciais:** a branch de consulta avulsa Pix R$15 uma vez por CNPJ/cliente autenticado, com reconsulta grátis, não foi tocada. AC014-R4 encerrada e sete casos aprovados preservados. Sem banco de produção, produção Vercel, pagamentos ou serviços contratados.
