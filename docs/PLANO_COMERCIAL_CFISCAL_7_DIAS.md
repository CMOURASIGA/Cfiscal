# CFiscal | Plano de comercialização por acesso de 7 dias
Data: 02/12/2026 | Situação: PROPOSTA TÉCNICA, não publicada | MVP funcional homologado: develop 701a566

## Premissa de negócio e escopo
- Produto vendido: acesso temporário de **7 dias corridos** ao CFiscal para simular cenários do exercício seguinte, importar NFS-e e gerar relatórios com premissas, memória de cálculo, data, versão das regras e ressalvas.
- Empresa, login, licença, pagamento e aceite de termos ficam no plano de controle do Access Management Service, que já usa Supabase. Dados fiscais e financeiros de uso permanecem **somente no localStorage** no navegador da pessoa.
- Cada compra concede uma janela de 168 horas após a confirmação do pagamento + aceite dos termos, segundo uma política de início a ser fechada antes do lançamento. Renovação SOMENTE mediante nova compra, sem renovação automática.
- **Preço definido: R$ 100,00 por compra avulsa**. Escopo: consulta de **múltiplas empresas/CNPJs** por um usuário nominal no mesmo navegador, sem limite artificial de CNPJs na oferta inicial. Canal de suporte a definir. Não anunciar nem cobrar antes da aprovação explícita do preço e das credenciais.
- Produto não é consultoria, parecer fiscal, apuração oficial, garantia de economia ou promessa de atualização normativa em tempo real.

## Decisão de checkout
Recomendação: **Checkout Pro, pagamento avulso, 7 dias de direito no Access**. Evita interpretar assinatura recorrente como compra que necessita de renovação manual. A API de Assinaturas do Mercado Pago é alternativa somente se desejada cobrança AUTOMÁTICA e claramente autorizada.
Documentação oficial:
- https://www.mercadopago.com.br/developers/pt/docs/checkout-pro-preferences/payment-notifications
- https://www.mercadopago.com.br/developers/pt/docs/subscriptions/overview
- https://www.mercadopago.com.br/developers/pt/docs/subscriptions/additional-content/your-integrations/notifications/webhooks

## Fluxo comercial proposto
1. Visitante abre landing page com escopo, preço, limites e demonstração usando dados sintéticos.
2. Cria conta e verifica e-mail via identidade central (Access); escolhe CNPJ/empresa participante.
3. Lê Termos de Uso (versão imutável), Política de Privacidade e Aviso Fiscal; confirma aceite explícito em página autenticada. O aceite não autoriza, por si só, marketing nem compartilhamento fiscal. Registrar usuário autenticado, CNPJ, data UTC, versão/hash SHA-256, IP com retenção limitada se justificada, user agent e ID de pedido. Confirmar e-mail com recibo e cópia dos termos.
4. Backend cria checkout Mercado Pago com external_reference própria para pedido, client_id e idempotency key; nenhuma credencial privada no frontend.
5. Webhook verificado (assinatura + consulta do status do pagamento à API MP) marca pedido como pago **uma vez**. Retorno do navegador nunca ativa licença sozinho.
6. Access registra licença por produto CFISCAL, usuário, tenant, pedido, status ACTIVE e vigência, somente se pagamento confirmado e aceite obrigatório válido. Se pagamento anterior ao aceite, marcar PAYMENT_APPROVED_AWAITING_TERMS; se aceite anterior ao pagamento, ORDER_AWAITING_PAYMENT.
7. CFiscal abre com acesso autenticado, consulta entitlement pela API protegida do Access e exige ACTIVE, tenant, produto, vigência e usuário válidos. Revalidar na abertura, troca de empresa, emissão/exportação e periodicamente; falha de rede não deve liberar funcionalidades pagas.
8. Avisar proximidade de expiração (ex.: 24 h antes). Ao expirar, bloquear funções de análise/exportação comercial e oferecer botão de renovar. **Permitir exportação única de backup dos dados locais e exclusão**, independentemente da licença, para evitar retenção coercitiva dos dados do usuário.
9. Renovação mediante NOVO pagamento confirmado: Access cria NOVA vigência a partir da data definida em política; se comprar antecipado, agregar 168 h ao prazo existente mediante regra explícita. Preservar histórico dos pedidos e termos.
10. Termo digital final (PDF ou HTML assinado pelo servidor com hash e metadados) é armazenado via integração Google Drive **servidor-servidor**, em pasta privada fornecida pelo titular da conta; manter também registro imutável no Access para não depender só do Drive. Nunca pedir ao usuário envio manual de aceite por e-mail como evidência única.

## Bloqueio e limitações do localStorage
- Sem backend, frontend estático público **não impõe cobrança nem licenciamento com segurança real**: JavaScript pode ser reproduzido/manipulado. Portanto um bloqueio de botão apenas NÃO é controle de acesso.
- Solução mínima para venda: infraestrutura de autenticação e gateway que exija sessão e direito ativo para servir/operar funcionalidades protegidas, especialmente geração de relatórios finais. O JS client-side carregado pode ser copiado, então venda é um direito de uso com barreiras razoáveis, não DRM inviolável.
- Dados fiscais continuam isolados POR NAVEGADOR/PERFIL/DISPOSITIVO. Trocar de navegador perde o acesso aos dados mesmo com licença paga. Backup JSON criptografado por senha é desejável antes da venda, com teste de restauração; **não armazenar senha/chaves no mesmo navegador**.
- Privacidade: não enviar XML, receitas, custos, dados bancários de descrição e notas fiscais ao Access, Mercado Pago, logs, analytics ou Drive. Esses sistemas recebem apenas dados mínimos de cobrança, identidade, licença e aceite.
- Não usar domínio público de homologação como ambiente comercial antes de auditoria de segurança e publicação separada.

## Estados de acesso
NOT_PURCHASED -> ORDER_PENDING -> PAYMENT_APPROVED_AWAITING_TERMS / TERMS_ACCEPTED_AWAITING_PAYMENT -> ACTIVE -> EXPIRING -> EXPIRED -> RENEWED
Transitions: REFUNDED, CHARGEBACK, REVOKED, SUSPENDED, CANCELLED. Cada atualização tem audit trail e idempotência.
**Política 7 dias:** expiration_at é UTC gerado no servidor, jamais Date.now()/localStorage.

## Estrutura sugerida sem novo banco
No Supabase já usado pelo Access: reutilizar tabelas de clientes, produtos, usuários, contratos, assinaturas e acessos onde possível; criar apenas tabelas compatíveis complementares para:
- purchase_orders: id, tenant_id, user_id, product_id, price_brl, currency, state, provider, external_reference, provider_payment_id, approved_at, created_at, idempotency_key;
- license_periods: id, access_subscription_id, purchase_order_id, starts_at, ends_at, status, audited_by;
- legal_documents: document_id, version, sha256, published_at, kind, content_uri, effective_from;
- legal_acceptances: acceptance_id, user_id, tenant_id, order_id, document_version, document_hash, accepted_at_utc, acceptance_method, evidence_hash, drive_file_id, archive_status, retention_until;
- webhook_events: provider_event_id, provider, type, received_at, processed_at, status, related_order_id, unique(provider_event_id) para reprocessamento seguro.
Validar nomenclatura e migrações contra schema real antes de executar SQL. Nenhum DDL aplicado neste plano.

## Contratos internos propostos
POST /api/cfiscal/checkout (autentica, produto e tenant -> link MP)
POST /api/webhooks/mercadopago (verifica origem, consulta MP, idempotência)
POST /api/cfiscal/terms/accept (registrar aceite assinado e versão)
GET /api/cfiscal/entitlement (Access valida status, vigência e termos)
GET /api/cfiscal/terms/receipt (gera/baixa termo aceito)
POST /api/cfiscal/renew (novo pedido, nunca prorroga sem confirmação)
POST /api/cfiscal/legal/archive (interno, Drive via service account/OAuth delegado autorizado).
API pública não expõe token MP, chave de Drive ou service role de Supabase.

## Conteúdo dos relatórios finais
- Identificação do titular/empresa e período de simulação.
- Premissas, dados faltantes, valores informados e hipóteses, competência e projeção.
- Cenários do Simples e IBS/CBS **somente se implementados e versionados**; nunca expor hipótese como imposto devido.
- Valor de tributos simulados, margem, custos, preço-alvo, limites e sensibilidade.
- Trilha de cálculo, referências oficiais, data/horário de emissão, versões do motor e da legislação utilizada.
- Aviso visível de que Receita Federal pode atualizar regras, layouts, interpretações e cronogramas após o relatório.
- Relatório técnico do contador com notas/detecção e resumo executivo empresário; cabeçalho e rodapé com status "simulação informativa".
- Exportação PDF e JSON consistente; hash do relatório para auditoria local opcional. Os arquivos de uso ficam com o usuário.

## Legal/comunicação
- Termo de Uso (licença temporal e alcance do serviço), Aviso de Risco Tributário (regras mutáveis e limitações), Política de Privacidade (tratamentos remotos vs locais), Política de Cancelamento/Reembolso, obrigação de exportação e aviso de perda de dados.
- Não usar cláusula geral para negar toda responsabilidade; revisão jurídica e contábil antes da venda, incluindo CDC e LGPD.
- Fiscal: indicar versão, data de checagem e fontes; sem atualização em tempo real, mostrar "última verificação" e aviso de desatualização. Nunca afirmar que o pagamento implica consultoria profissional.
- Separar aceite contratual de consentimentos opcionais; base legal LGPD a ser validada pelo jurídico. Guardar registros de aceite necessários à prova e aos deveres legais com controle de acesso e retenção definida.

## Critérios de aceite comercial (bloqueantes)
- Cliente sem pagamento não abre sessões pagas; pagamento pendente/rejeitado/refund/chargeback não ativa ou suspende acesso.
- Cliente pago e sem aceite não abre CFiscal. E-mail com recibo de aceite e protocolo; arquivo remoto comprovado no Drive e referência imutável no Access.
- Licença ativa 168 horas verificadas no servidor; expirou, bloqueio sem apagar dados; renovou, libera novamente.
- Troca de CNPJ ou de conta não empresta entitlement.
- Webhook duplicado/out-of-order não duplica semanas nem altera estado indevidamente; reconciliação periódica.
- Aba offline, manipulação de relógio, alteração de localStorage e sessão revogada não conseguem renovar prazo.
- Não enviar XMLs ao Drive/Access; backup local recuperável; exportação de dados sem assinatura.
- Confirmar 7 dias de preço e renovação **não automática**, sem mensagens de cobrança recorrente.
- Auditoria das versões e disclaimer de cada relatório e fonte tributária.
- E2E em Chromium/Firefox, desktop/390 px, PDF A4, JSON, expiração, cancelamento e reteste de isolamento.

## Decisões pendentes
1. **Decidido:** R$100,00/7 dias, múltiplas empresas em um navegador, um usuário nominal por licença. **Pendente:** marco exato de início (recomendação: após os dois eventos, pagamento confirmado e aceite válido).
2. Conta Mercado Pago já existe; criar uma **aplicação Checkout Pro** e configurar as credenciais de TESTE no ambiente seguro do Access, sem compartilhá-las pelo chat. Nome comercial/conta vendedora específicos a confirmar.
3. Caminho/ID da pasta privada no Google Drive (será informado posteriormente); credencial/identidade com escrita e política de retenção.
4. Política de cancelamento/reembolso, suporte e prazo máximo de disponibilidade; revisão jurídica e fiscal.
5. Hospedagem comercial e modelo de autorização a implantar; não lançar serviço apenas com proteção em JS.
