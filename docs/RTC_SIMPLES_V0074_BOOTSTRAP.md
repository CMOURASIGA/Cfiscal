# Simples Nacional 1.0.2 com bases V0073 e V0074

Execução isolada em 11/12/2026. O commit oficial do Simples é a926d5a76095ac0295a6612a9a54db7ffead2396. O README dessa revisão instrui copiar flyway/ do Regime Regular. O CFiscal em motores.py só faz essa cópia se a pasta de destino ainda não existe. Cada motor roda Maven com seu próprio diretório de trabalho e cria calculadora/db/calculadora-pro.db ali. A origem das migrações é comum e os arquivos SQLite são independentes. No perfil offline, o Spring abre o banco em mode=ro.

## Instalação e reinício

Foram feitas duas cópias limpas das mesmas fontes do Simples. Em sn-73 foi copiada a pasta flyway/ de f1eebd7ce3157423b1a6aaca7dc1d6c3395452c4. Em sn-74 a origem foi 0d4b073da96db8d015e50736d1552bbc7623224e. Em cada instalação, com Temurin 25.0.5.1+2 e Maven 3.9.5:

```sh
mkdir -p calculadora/db
mvn -B -DskipTests -Dflyway.configFiles=./flyway/flyway-pro.conf flyway:migrate package
```

O plugin efetivo flyway:12.4.0:migrate aplicou 73 e 74 migrações. Na cópia de reuso da instalação V0073, executamos o mesmo objetivo flyway:migrate em três etapas:

| Migrações disponíveis no disco | Resultado observado |
|---|---|
| Pasta V0073 já existente | Schema 0073 atualizado, zero migrações |
| Mesma pasta acrescida apenas do SQL oficial V0074 | Uma migração, schema 0074 |
| Novo reinício com a mesma pasta atualizada | Schema 0074 atualizado, zero migrações |

Consequência para uma futura troca de pin: o launcher atual preserva uma cópia antiga de flyway/ em uma instalação reutilizada. A atualização incremental funcionou quando o arquivo novo estava presente.

## Caso 201

Foi usado o mesmo JAR do Simples (SHA-256 550b3e405bd8a9b9bc468954c24d0566325a01535fe30be46e9965f80b03c2d9) com os dois diretórios de trabalho. Para o vetor NFS-e sintético de R$ 500, NBS 122012000, cClassTrib 200028, tpDoc 91, nas quatro datas de 2026 a API devolveu HTTP 422 e VSN-015 por tipo de documento não suportado. Esses casos não produziram valor. Em 15/03/2027 houve HTTP 200 e CALCULADO nos dois, com IBS de R$ 6,25, CBS de R$ 13,75 e total R$ 20,00. As respostas de erro coincidiram após retirar somente o timestamp e a resposta de sucesso coincidiu integralmente.

Como controle independente da mudança de base, a consulta direta ao catálogo local do Simples para NBS 101021100 e cClassTrib 200045 encontrou 020202 em V0073 e 020201 em V0074 tanto em 01/12 como em 06/12. Ambas retornaram 020201 em 30/11 e 020202 em 07/12. Esta consulta mede a vigência no SQLite do Simples. O vetor HTTP mede a resposta da aplicação.

[Respostas e item sintético](evidencias/rtc-simples-v0074-observado.json)

## Reprodução HTTP e controle de catálogo

Salvar como sn-probe.py ao lado de sn-73, sn-74 e jdk-25.0.5.1+2, após os dois bootstraps acima. Executar `python3 sn-probe.py`.

```python
import json, os, pathlib, sqlite3, subprocess, time, urllib.request
from urllib.error import HTTPError, URLError
root=pathlib.Path(__file__).resolve().parent
url=urllib.request.build_opener(urllib.request.ProxyHandler({}))
item=dict(numero=201,cAtivSN='07',cClassTrib='200028',baseCalculo='500.00',valorImpostoSeletivo='0.00',pIBSSN='1.25',pCBSSN='2.75',nbs='122012000',tribISSQN='1',tpRetISSQN='1')
result={'item':item,'runs':{}}
for version in ('73','74'):
    base=root/('sn-'+version)
    db=sqlite3.connect(f'file:{base}/calculadora/db/calculadora-pro.db?mode=ro',uri=True)
    history=db.execute('select version from flyway_schema_history where success=1 order by installed_rank desc limit 1').fetchone()[0]
    query="""select distinct io.IOIC_CD from CLASSIF_NBS_INDOP_LC c join INDICADOR_OPERACAO_IBS_CBS io on c.CNIL_IOIC_ID=io.IOIC_ID join CLASSIFICACAO_TRIBUTARIA ct on ct.CLTR_ID=c.CNIL_CLTR_ID where c.CNIL_NBS_CD='101021100' and ct.CLTR_CD='200045' and io.IOIC_CD in ('020201','020202') and ? between c.CNIL_INICIO_VIGENCIA and coalesce(c.CNIL_FIM_VIGENCIA,?) order by 1"""
    env=dict(os.environ,VERSAO_URL='http://127.0.0.1:1',OTEL_SDK_DISABLED='true')
    port=18900+int(version)
    api=f'http://127.0.0.1:{port}/api/calculadora'
    with (base/'probe.log').open('w') as log:
        proc=subprocess.Popen([str(next(root.glob('jdk-*/bin/java'))),'-Xmx512m','-jar',str(root/'sn-73/target/api-simples-nacional.jar'),'--spring.profiles.active=offline','--server.address=127.0.0.1',f'--server.port={port}'],cwd=base,env=env,stdout=log,stderr=subprocess.STDOUT)
        try:
            for attempt in range(60):
                if proc.poll() is not None: raise RuntimeError('startup')
                try:
                    url.open(api+'/simples-nacional/atividades?data=2027-01-01',timeout=2).close()
                    break
                except HTTPError: break
                except URLError: time.sleep(1)
            else: raise RuntimeError('timeout')
            rows={}
            for day in ('2026-11-30','2026-12-01','2026-12-06','2026-12-07','2027-03-15'):
                inp=dict(id='sn-201-sintetico',versao='2.0.0',data=day,tpDoc='91',CRT='1',itens=[item])
                req=urllib.request.Request(api+'/observabilidade/simples-nacional',data=json.dumps(inp).encode(),headers={'Content-Type':'application/json'})
                try: response=url.open(req,timeout=15)
                except HTTPError as err: response=err
                with response: rows[day]={'indOpCatalogo':[r[0] for r in db.execute(query,(day,day))],'http':response.status,'body':json.load(response)}
            result['runs'][history]=rows
        finally:
            proc.terminate()
            proc.wait(timeout=20)
            db.close()
(root/'sn-observado.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
```
