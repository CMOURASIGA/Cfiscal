# CFiscal | Acompanhamento das calculadoras abertas da Receita Federal

Levantamento em 01/12/2026, com fontes públicas oficiais e respectivos repositórios GitHub.
**Objetivo:** acompanhar contratos e versões sem assumir que o motor oficial já está conectado ao frontend do CFiscal.

| Projeto da RFB | Release consultada | Publicação | Aplicação futura |
| --- | --- | --- | --- |
| calculadora-rtc-regime-regular | 1.7.3 | 26/11/2026 | CBS/IBS do regime regular, classificação tributária, documentação da API |
| calculadora-rtc-simples-nacional | 1.0.2 | 20/11/2026 | CBS/IBS do Simples, estados de cálculo e dados do PGDAS |
| calculadora-rtc-gerador-danfse | release latest não retornou uma versão | consultado em 01/12/2026 | gerar DANFSe PDF via serviço Go/HTTP |

**Fontes:**
- https://github.com/ReceitaFederal/calculadora-rtc-regime-regular/releases
- https://github.com/ReceitaFederal/calculadora-rtc-regime-regular/blob/main/CHANGELOG.md
- https://github.com/ReceitaFederal/calculadora-rtc-simples-nacional/releases
- https://github.com/ReceitaFederal/calculadora-rtc-simples-nacional/blob/main/CHANGELOG.md
- https://github.com/ReceitaFederal/calculadora-rtc-gerador-danfse
- https://www.gov.br/receitafederal/pt-br/assuntos/noticias/2026/novembro/receita-federal-publica-primeiro-codigo-fonte-aberto-no-github-e-amplia-transparencia-da-reforma-tributaria

## Consequências para o produto

1. **Separar os motores:** o DAS hipotético construído com tabelas dos Anexos III/V não equivale ao cálculo oficial IBS/CBS do Simples e nem ao regime regular. Nunca misturar somas ou indicar dupla cobrança.
2. **Estados do motor:** a calculadora do Simples diferencia itens não calculados por dados ausentes ou inadmissíveis. Expor informação faltante e motivo, em vez de valores de tributo fabricados.
3. **Regras versionadas:** registrar versão da ferramenta, versão da tabela, data da competência e versão do cClassTrib/CST quando usados.
4. **Não ligar diretamente ao navegador:** a versão da Vercel só usa localStorage. Integrações oficiais exigem backend, gerenciamento de credenciais, segurança, testes e isolamento multiempresa.
5. **DANFSe:** o serviço Go oferece endpoint /api/danfse, mas a entrega no CFiscal web permanece indisponível até instalação e integração de backend autorizadas.
6. **Contratos e compatibilidade:** mudanças de estruturas e schemas devem ser verificadas com fixtures sintéticas e testes de integração; não instalar dependências externas sem revisão.
7. **Confidencialidade:** XML real, dados bancários de descrições, CNPJ de cliente, log de execução e payloads fiscais não serão publicados no GitHub.

## Homologação e próximas decisões

- Atualizar este registro sempre que novos releases forem incorporados ao desenvolvimento.
- Compor uma suíte de contratos com XMLs **sintéticos** para notas de serviço e casos do Simples de 2027.
- Preparar camada de API do lado servidor e adaptadores desacoplados por motor, somente após a arquitetura do backend ser aprovada.
- Confirmar diferenças entre regras oficialmente vigentes e exemplos matemáticos exibidos ao empresário.
- Não alterar main ou promover a Vercel para produção por causa deste levantamento.

Estado em 01/12/2026: **repositórios verificados; nenhuma API oficial nova foi conectada ao CFiscal**.
