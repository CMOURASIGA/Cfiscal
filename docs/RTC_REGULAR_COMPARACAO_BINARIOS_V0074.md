# Comparação executada do Regime Regular no CFiscal

Execução local em 11/12/2026, sem credenciais ou dados de clientes. Compilação a partir de dois commits de release confirmados no repositório ReceitaFederal/calculadora-rtc-regime-regular. Os SHA-256 abaixo identificam os JARs desta compilação local.

| Motor | Commit oficial | Flyway | SHA-256 do JAR |
|---|---|---|---|
| 1.7.2 | f1eebd7ce3157423b1a6aaca7dc1d6c3395452c4 | 73 migrações | c189d5b77aabb815b9aaf121aaed00eff0a6f9559c8227576eb67fb569cf2cf8 |
| 1.7.3 | 0d4b073da96db8d015e50736d1552bbc7623224e | 74 migrações | 0fc279ab22cac262c0da46cea9442c6c5836cd374e44fec198049daf40d7c23b |

## Classificação e vigência

Em cada linha, o motor validou o indicador indicado e rejeitou o outro para NBS 101021100 e cClassTrib 200045. A rota foi POST /api/calculadora/nfse/indicador-operacao/validate, com cTribNac omitido.

| Data | cIndOp válido em 1.7.2 | cIndOp válido em 1.7.3 |
|---|---|---|
| 30/11/2026 | 020201 | 020201 |
| 01/12/2026 | 020202 | 020201 |
| 06/12/2026 | 020202 | 020201 |
| 07/12/2026 | 020202 | 020202 |
| 01/01/2027 | 020202 | 020202 |

## Cálculo observado

Controle de valor independente da combinação acima. Serviço NBS 122011200, CST 200, cClassTrib 200028, base R$ 1.200,00, município 4314902. As respostas de cálculo de ambas as versões foram iguais em cada par de entradas. No total, 40 chamadas retornaram HTTP 200, inclusive as inconsistências por item.

| Datas | Alíquotas | Estado do item em ambos | CBS | IBS |
|---|---|---|---:|---:|
| Quatro datas de 2026 | Omitidas | CALCULADO | 4,32 | 0,48 |
| Quatro datas de 2026 | Informadas | INCONSISTENCIA_ENTRADA, REG-036 | — | — |
| 01/01/2027 | Omitidas | INCONSISTENCIA_ENTRADA, REG-037 | — | — |
| 01/01/2027 | Informadas (8,8% / 0,05% / 0,05%) | CALCULO_SIMULADO | 42,24 | 0,48 |

## Reprodução

Extrair os arquivos-fonte oficiais por SHA do codeload.github.com/ReceitaFederal/calculadora-rtc-regime-regular/tar.gz/<SHA> em diretórios irmãos, ao lado do JDK Temurin 25.0.5.1+2. Em cada diretório de fontes, com JAVA_HOME apontando para esse JDK, executar os comandos abaixo. Usamos Maven 3.9.5, cache de dependências temporário e proxy do ambiente para downloads públicos.

```sh
mkdir -p calculadora/db
mvn -B -DskipTests -Dflyway.configFiles=./flyway/flyway-pro.conf flyway:migrate package
sha256sum target/api-regime-geral.jar
```

Salvar o script abaixo como compare.py na pasta pai e executar `python3 compare.py`. Ele inicia um JAR por vez em loopback, recolhe os corpos HTTP completos em observado.json e encerra o processo. A medição abrange o motor Regular e estes vetores. O bootstrap do Simples em base existente e o fluxo Access com GoTrue são verificações separadas.

```python
import glob, json, os, pathlib, subprocess, time, urllib.request, urllib.error
root=pathlib.Path(__file__).resolve().parent
opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
result={}
for prefix,version,port in [('f1e','1.7.2',18772),('0d4','1.7.3',18773)]:
    src=next(root.glob('calculadora-*-' + prefix + '*'))
    jar=next((src/'target').glob('*.jar'))
    base=f'http://127.0.0.1:{port}/api/calculadora/'
    def post(path,payload):
        req=urllib.request.Request(base+path,data=json.dumps(payload).encode(),headers={'Content-Type':'application/json'})
        try:
            resp=opener.open(req,timeout=10)
        except urllib.error.HTTPError as err:
            resp=err
        with resp:
            return [resp.status,json.load(resp)]
    env=dict(os.environ,VERSAO_OFFLINE_URL='http://127.0.0.1:1',OTEL_SDK_DISABLED='true')
    with (src/'local.log').open('w') as log:
        proc=subprocess.Popen([str(next(root.glob('jdk-*/bin/java'))),'-Xmx512m','-jar',str(jar),'--server.address=127.0.0.1',f'--server.port={port}','--spring.profiles.active=offline'],cwd=src,env=env,stdout=log,stderr=subprocess.STDOUT)
        try:
            for i in range(120):
                if proc.poll() is not None: raise RuntimeError('startup '+version)
                try:
                    with opener.open(base+'dados-abertos/versao',timeout=2) as resp: break
                except OSError: time.sleep(1)
            else: raise RuntimeError('readiness '+version)
            for day in ['2026-11-30','2026-12-01','2026-12-06','2026-12-07','2027-01-01']:
                row={}
                for code in ['020201','020202']:
                    row[code]=post('nfse/indicador-operacao/validate',dict(cClassTrib='200045',nbs='101021100',cIndOp=code,dataOcorrenciaFatoGerador=day))
                item=dict(numero=1,nbs='122011200',cst='200',cClassTrib='200028',baseCalculo=1200)
                for mode in ['sem','manual']:
                    if mode=='manual': item['aliquotasNominais']=dict(cbs=8.8,ibsEstadual=0.05,ibsMunicipal=0.05)
                    row[mode]=post('observabilidade/regime-geral',dict(id='6194602ea71cbf9431c236de4409d920',versao='1.0.0',dhFatoGerador=day+'T10:00:00-03:00',municipio=4314902,uf='RS',itens=[item]))
                result.setdefault(version,{})[day]=row
        finally:
            proc.terminate()
            proc.wait(timeout=30)
    (root/'observado.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
```
