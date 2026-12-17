# Changelog — `vibra-oper-opsul-blitz-sms`

## [v1.10.0] — 2026-12-17
### Saneamento de Dados & Blindagem Anti-Duplicidade (`orgd15f46d4`)
- **Deduplicação comprovada de `opsul_blitzsmses` (backup integral em `_backup_saneamento_blitz_2026-12-17/`):**
  - Removidas **50 replicações estritamente comprovadas** (`47` idênticas em todos os campos de checklist/obs + `3` reenvios de clique múltiplo do App Web em janela ≤ 10 min), reduzindo `opsul_blitzsmses` de **4.434 → 4.384** (`0` duplicidades idênticas restantes).
- **Canonização de Responsáveis & Inativação de Desligados (cruzamento Entra ID):**
  - Unificados **61 grupos de grafias/acentos/erros de digitação da mesma pessoa** (**74** linhas duplicadas removidas em `opsul_responsavels` após religação de **1.210** registros históricos em `opsul_blitzsmses`).
  - Inativados (`opsul_ativo = false`, preservando 100% do histórico de Blitz) **161** registros correspondentes a ex-colaboradores desligados/desabilitados no Entra ID, apelidos ambíguos e rótulos genéricos (`422 → 348` registros totais: **187 ativos canônicos** com `0` duplicatas de nome/e-mail e `23` ativos da BAERI).
- **Blindagem em 3 Camadas contra Novas Replicações:**
  1. **Fluxo [`OPER_OPSUL - API Blitz de SMS (Com Login)`](./flows/oper_opsul_api_blitz_de_sms/definition.wdl.json) (`592191f7-47d9-f111-84e8-e4fade0322c2`):** janela de `Verificar_Duplicidade_Recente` ampliada de `5 min → 30 min`, `Buscar_Responsavel_Dataverse` restrito a `opsul_ativo eq true` e `trim()` em `opsul_responsavel_nome`.
  2. **Formulário [`webresources/opsul_blitz_sms_app_v5.html`](./webresources/opsul_blitz_sms_app_v5.html) (`3a3db97a-e6f3-f111-a5eb-7ced8da84e70`):** `INITIAL_RESPONSAVEIS` saneado de `411 → 187` colaboradores ativos no Entra ID (`0` desligados, `0` duplicados) + trava anti-reenvio em `localStorage` (`5 min` por `(data, base, placa, responsável)`).
  3. **Painel Regional [`webresources/opsul_painel_regional_blitz.html`](./webresources/opsul_painel_regional_blitz.html) (`1811d017-fef9-f111-a2d0-70a8a5a985b4`):** snapshots `Wu` (`4.384` linhas) e `ku` (`187` ativos) reconstruídos direto do banco limpo, prioridade do merge invertida para dados ao vivo (`O`) sempre sobrescreverem `Wu`, e filtro `opsul_ativo !== false` na carga de responsáveis.

## [v1.9.1] — 2026-12-17
### Alterado (Publicação In-Place — mesmo link canônico)
- **Cabeçalho simplificado + Logo Oficial Vibra em [`webresources/opsul_painel_regional_blitz.html`](./webresources/opsul_painel_regional_blitz.html):**
  - Substituído o quadrado `VB` pela logo oficial da Vibra Energia (PNG transparente embutido em alta definição).
  - Removidos os textos redundantes do cabeçalho (`OPER_OPSUL`, badge `v3`, pílula `Dataverse OPER_OPSUL · Sincronizado ...` e sufixo `· OPSUL - Sul e Sudeste`), mantendo apenas **Logo Vibra + Título (`Painel Regional · Blitz de SMS`) + `SSO: <usuário>`** (com o horário de sincronização preservado no tooltip do botão atualizar).
  - Publicado in-place (`PATCH` + `PublishXml` HTTP `204`) no WebResource canônico `1811d017-fef9-f111-a2d0-70a8a5a985b4` sem alterar a URL dos usuários.

## [v1.9.0] — 2026-12-17
### Alterado & Consolidado
- **Consolidação Canônica do Painel Regional e Roteadores SSO no `orgd15f46d4.crm2.dynamics.com`:**
  - Criação e publicação do WebResource canônico [`webresources/opsul_painel_regional_blitz.html`](./webresources/opsul_painel_regional_blitz.html) (`1811d017-fef9-f111-a2d0-70a8a5a985b4`, displayname `"OPER_OPSUL - Painel Regional Blitz de SMS (Canônico SSO)"`) na solução `OPER_OPSUL`.
  - Conversão de `opsul_painel_regional_blitz_v6.html` (`3c3db97a-e6f3-f111-a5eb-7ced8da84e70`) em roteador fino para `opsul_painel_regional_blitz.html` preservando `search` e `hash`.
  - Substituição de [`webresources/opsul_blitz_sms_app.html`](./webresources/opsul_blitz_sms_app.html) (`246bf32a-48d9-f111-84e8-e4fade0322c2`) por roteador fino apontando para `opsul_blitz_sms_app_v5.html` (removendo referências legadas a `org3359db9c` e `v4`).
  - Criação e ativação do fluxo **`OPER_OPSUL - Painel Regional Blitz de SMS (Link Único)`** (`9ba6853f-fef9-f111-a2d0-70a8a5a985b4` / ProcessSimple `4c48c4f2-2e17-9a7e-3fbf-0c79e8ae3fa1`) na solução `OPER_OPSUL`, redirecionando para `opsul_painel_regional_blitz.html?v=@{ticks(utcNow())}` com headers anti-cache.
- **Correção de 404 no Alerta Teams da Blitz (`org165415fc.crm.dynamics.com`):**
  - Atualização do fluxo [`OPER_OPSUL - Alerta de Desvio Blitz de SMS no Teams (BAERI)`](./flows/oper_opsul_alerta_desvio_blitz_teams_baeri/definition.wdl.json) (`d5c4bed7-10da-f111-84e8-000d3a8cdf8c`) substituindo `opsul_blitz_sms_app_v4.html` por `opsul_blitz_sms_app_v5.html`, com `PublishXml`, reativação (`statecode: 1, statuscode: 2`) e sincronização dos snapshots JSON locais.

## [v1.8.0] — 2026-12-09
### Alterado & Migrado
- **Migração completa do Portal Web e SSO de `org3359db9c.crm.dynamics.com` (Default) para `orgd15f46d4.crm2.dynamics.com` (`Cristian Ferreira Carlos`):**
  - Atualização de `OFFICIAL_SSO_URL`, `btnAuthRedirect` e validação de hostname em [`webresources/opsul_blitz_sms_app.html`](./webresources/opsul_blitz_sms_app.html) e publicação dos WebResources (`opsul_blitz_sms_app.html`, `opsul_blitz_sms_app_v5.html`, `opsul_blitz_sms_painel_v6.html`) em `orgd15f46d4.crm2.dynamics.com`.
  - Sincronização do fluxo [`OPER_OPSUL - Portal Web Blitz de SMS (Com Login)`](./flows/oper_opsul_portal_web_blitz_de_sms/definition.wdl.json) (`38abac2b-332e-58e2-31ea-7e092597d2d7`) redirecionando para `https://orgd15f46d4.crm2.dynamics.com/WebResources/opsul_blitz_sms_app_v5.html`.
  - Provisionamento em lote via BAP API + atribuição de papel `Salesperson` para **229 colaboradores ativos `@vibraenergia.com.br`** no `orgd15f46d4` (cobrindo 100% das tabelas Dataverse, 3 listas do Teams, 76 registrantes históricos de Blitz nas 10 bases e 100% dos colaboradores ativos da BAERI).
  - Documentação completa da migração consolidada em [`docs/MIGRACAO_AMBIENTE_ORGD15F46D4_2026-12-09.md`](./docs/MIGRACAO_AMBIENTE_ORGD15F46D4_2026-12-09.md).

## [v1.7.0] — 2026-11-16
### Alterado & Corrigido
- **Migração do Portal Web (`opsul_blitz_sms_app.html`) para o ambiente corporativo `Petrobras Distribuidora S/A (default)` (`https://org3359db9c.crm.dynamics.com`):**
  - Criação da solução `OPER_OPSUL` (`784fe957-dae1-f111-84ea-0022482fe438`, publisher `opsul`) e publicação do Web Resource `opsul_blitz_sms_app.html` (`7b4fe957-dae1-f111-84ea-0022482fe438`) no ambiente corporativo default, onde os colaboradores `@vibraenergia.com.br` estão licenciados e possuem papel `Basic User` (`prvReadUser`, `prvReadWebResource`, `prvReadOrganization`).
  - Correção do bloqueio de acesso para funcionários Vibra que ocorria quando o Web Resource apontava apenas para o ambiente individual `Cristian Ferreira Carlos` (`orgd15f46d4.crm2.dynamics.com`, SKU `Developer` com apenas 63 usuários).
  - Sincronização do Web Resource no ambiente `orgd15f46d4.crm2.dynamics.com` (`246bf32a-48d9-f111-84e8-e4fade0322c2`) para redirecionar automaticamente acessos ao endereço antigo para `https://org3359db9c.crm.dynamics.com/WebResources/opsul_blitz_sms_app.html`.
- **Trava Estrita de Domínio Corporativo (`@vibraenergia.com.br`):**
  - Em `verifyCorporateSession()` e na guarda do evento `submit` de [`webresources/opsul_blitz_sms_app.html`](./webresources/opsul_blitz_sms_app.html), a validação passa a consultar `internalemailaddress` e `domainname` em `/api/data/v9.2/systemusers(...)`, bloqueando contas convidadas (`#EXT#`) ou de outros domínios e liberando o acesso exclusivamente para usuários `@vibraenergia.com.br`.
- **Regras Canônicas de Transportadora e Refinamento de Match do Responsável:**
  - Inclusão de `CANONICAL_TRANSP_RULES`, `canonicalizeTransportadora()` e `unifyTransportadorasCatalog()` em [`webresources/opsul_blitz_sms_app.html`](./webresources/opsul_blitz_sms_app.html) para unificação canônica e exibição das variações consolidadas no Combobox de Transportadora, além de mensagem dinâmica de alerta por base (`Blitz SSMA ${payload.base}`) no banner de confirmação.
  - Refinamento em `lockResponsavelFromCorporateLogin()` com correspondência por primeiro/último token e fallback Fuzzy (`>= 750`) preservando o nome da sessão autenticada.
- **Atualização e Renomeação dos Fluxos (`4a9ba077-4920-ea16-ae45-293f56eb85e3`):**
  - [`OPER_OPSUL - Portal Web Blitz de SMS (Com Login)`](./flows/oper_opsul_portal_web_blitz_de_sms/definition.wdl.json) (`8bfaac34-48d9-f111-84e8-e4fade0322c2`): renomeado de `(Sem Login)` para `(Com Login)` e atualizado na ação `Response_Portal_HTML` para redirecionar para `https://org3359db9c.crm.dynamics.com/WebResources/opsul_blitz_sms_app.html`.
  - [`OPER_OPSUL - API Blitz de SMS (Com Login)`](./flows/oper_opsul_api_blitz_de_sms/definition.wdl.json) (`592191f7-47d9-f111-84e8-e4fade0322c2`): renomeado de `(Sem Login)` para `(Com Login)`, mantendo gravação na tabela `opsul_blitzsmses` e alertas no Teams.
  - **Nota operacional:** no ambiente `Petrobras Distribuidora S/A (default)`, o usuário possui `prvCreateWebResource` sem `prvWriteWebResource`; futuras edições no HTML exigem publicar uma nova versão de Web Resource (ex.: `opsul_blitz_sms_app_v2.html`) e atualizar o redirecionamento do fluxo Portal Web.

## [v1.6.0] — 2026-11-06
### Adicionado & Alterado
- **Busca Inteligente Fuzzy de Transportadora + Unificação de Variações para o Dashboard (`Power Bi - Blitz SMS`):**
  - Substituição do `<datalist>` simples pelo Combobox inteligente `#transpComboWrapper` (`#inpTranspSearch`, `#inpTransportadora`, `#transpDropdown`) no formulário [`webresources/opsul_blitz_sms_app.html`](./webresources/opsul_blitz_sms_app.html).
  - **Catálogo Unificado de 383 Transportadoras Canônicas (a partir de 1.367 grafias brutas das 3.761 Blitz históricas):** A função `clean_transp_key()` remove ruídos societários/genéricos (`TRANSPORTADORA`, `TRANSPORTES`, `RODOVIARIO`, `LOGISTICA`, `LTDA`, `SA`, `EIRELI`, `ME`, `EPP`) e agrupa variações históricas sob a grafia canônica mais frequente no banco (ex.: `ADEMIR TRANSPORTES` / `ADEMIR TRANSPORTE` -> **`ADEMIR`**; `TRANSPORTADORA NICHELE LTDA` / `NICHELE LTDA` -> **`NICHELE`**; `BUDEL TRANSPORTES LTDA` -> **`BUDEL`**; `DALCOQUIO` -> **`DALÇOQUIO`**).
  - **Motor de Busca Fuzzy Multi-Critério (`transpFuzzyScore`):** Combina correspondência exata, prefixo de nome/núcleo, substring, aliases históricos, subsequência e **Distância de Levenshtein** por token (tolerante a erros de digitação e falta de acentuação), além de permitir o cadastro em 1 clique de novas transportadoras (`+ Cadastrar nova transportadora: "..."`).
  - **Compatibilidade 100% preservada com o Dashboard e Banco Relacional (`opsul_blitzsms`):** Nenhuma coluna ou tabela foi alterada; a coluna `opsul_transportadora` passa a receber nomes padronizados, evitando a fragmentação de barras e indicadores por transportadora no Power BI.

## [v1.5.0] — 2026-11-06
### Alterado
- **Bloqueio de Seleção Manual de Terceiros — Responsável Vinculado Exclusivamente ao Login Corporativo Vibra SSO (100% Compatível com o Banco Atual):**
  - Remoção da lista/seletor de escolha de nomes de terceiros (`#respDropdown`, `#btnToggleRespDropdown`, `#btnClearResp`, `localStorage.opsul_saved_responsavel`) no formulário [`webresources/opsul_blitz_sms_app.html`](./webresources/opsul_blitz_sms_app.html).
  - O campo **Nome do Responsável pela Blitz** agora é `readonly` (`🔒 AUTOMÁTICO (LOGIN CORPORATIVO)`) e preenchido automaticamente a partir da sessão autenticada no Microsoft Entra ID / Dataverse (`/api/data/v9.2/WhoAmI` + `/api/data/v9.2/systemusers`).
  - **Compatibilidade total sem alteração no banco de dados:** A função `lockResponsavelFromCorporateLogin()` normaliza o nome do usuário autenticado contra o catálogo histórico de 372 nomes (`opsul_responsavel`) quando já existente e envia os mesmos campos `responsavel_nome` (`opsul_responsavel_nome`) e `responsavel_email` (`opsul_responsavel_email`) para a tabela `opsul_blitzsms` (`opsul_blitzsmses`), sem exigir qualquer mudança estrutural no Dataverse.

## [v1.4.0] — 2026-11-06
### Adicionado
- **Alerta Automático de Desvios no Microsoft Teams para a Unidade `BAERI` (Grupo `Blitz SSMA BAERI`):**
  - Provisionamento das colunas `opsul_alerta_teams_ativo` (`Boolean`) e `opsul_destinatarios_teams` (`String(500)`) na tabela `opsul_base` (`opsul_bases`) no Microsoft Dataverse, permitindo habilitar ou desabilitar alertas por base sem alterar código.
  - Ativação inicial na base **`BAERI`** (`45684e05-47d9-f111-84e8-e4fade0322c2`) apontando para o chat em grupo **`Blitz SSMA BAERI`** (`conversationId`: `19:063ca6b11e714dc8b17d26e11c0ebd40@thread.v2`).
  - Criação e ativação do fluxo [`OPER_OPSUL - Alerta de Desvio Blitz de SMS no Teams (BAERI)`](./flows/oper_opsul_alerta_desvio_blitz_teams_baeri/definition.wdl.json) (`d5c4bed7-10da-f111-84e8-000d3a8cdf8c` no ambiente `898c553e-12ff-e6c6-8b11-bc7586165a03`), utilizando a conexão `shared_teams` (`new_sharedteams_c3243`, ação `PostCardToConversation`, `location: "Group chat"`, `poster: "Flow bot"`) para publicar um **Adaptive Card v1.4 puramente informativo (sem botões de ação)** contendo protocolo, data, base, placa CT/frete, transportadora, responsável pela Blitz, sessão SSO do tablet, total de itens reprovados, fotos anexadas e detalhamento de todos os desvios apontados.
  - Evolução do fluxo [`OPER_OPSUL - API Blitz de SMS`](./flows/oper_opsul_api_blitz_de_sms/definition.wdl.json) (`592191f7-47d9-f111-84e8-e4fade0322c2`) com as etapas `Compor_Resumo_Desvios_Blitz`, `Obter_Config_Base_Teams` e `Cond_Notificar_Desvio_BAERI_Teams` -> `Disparar_Aviso_Teams_BAERI`.

## [v1.3.0] — 2026-11-06
### Alterado
- **Exigência de Login Corporativo no Ambiente Vibra (Microsoft Entra ID / Dataverse SSO):**
  - O aplicativo [`webresources/opsul_blitz_sms_app.html`](./webresources/opsul_blitz_sms_app.html) agora exige sessão corporativa ativa no ambiente Vibra (`https://orgd15f46d4.crm2.dynamics.com/WebResources/opsul_blitz_sms_app.html`), validando a identidade via `/api/data/v9.2/WhoAmI` e `/api/data/v9.2/systemusers` antes de desbloquear o formulário (`#authGateOverlay`).
  - O fluxo [`OPER_OPSUL - Portal Web Blitz de SMS`](./flows/oper_opsul_portal_web_blitz_de_sms/definition.wdl.json) (`8bfaac34-48d9-f111-84e8-e4fade0322c2`) deixou de servir o HTML sem login e agora responde com `HTTP 302 Found` redirecionando para `https://orgd15f46d4.crm2.dynamics.com/WebResources/opsul_blitz_sms_app.html` (forçando o login Microsoft Entra ID `@vibraenergia.com.br` quando o usuário não estiver autenticado).
  - Preenchimento e envio automático do e-mail do usuário autenticado na sessão (`responsavel_email` -> `opsul_responsavel_email`) na gravação da Blitz de SMS, mantendo o seletor `Responsável pela Blitz` (`opsul_responsavel_nome`) aberto para suportar **tablets compartilhados em base** (ex.: gerente autentica o tablet no ambiente Vibra e múltiplos operadores selecionam seu próprio nome ao executar a Blitz).

## [v1.2.0] — 2026-11-06
### Removido
- **Remoção da Decisão de Bloqueio (`opsul_motorista_bloqueado`):**
  - Remoção do bloco visual `"Decisão Crítica: Motorista / CT Bloqueado?"` (`#decisionBar`, `#inpBloqueado`, `selectBloqueado()`, `updateDecisionRecommendation()`) da Seção 03 do Portal Web [`webresources/opsul_blitz_sms_app.html`](./webresources/opsul_blitz_sms_app.html), que agora foca em **Observações Gerais e Fechamento da Blitz**.
  - Remoção da propriedade `motorista_bloqueado` / `item/opsul_motorista_bloqueado` no trigger, na ação `Criar_Registro_Blitz_Dataverse` e no `Response_OK` do fluxo [`OPER_OPSUL - API Blitz de SMS (Sem Login)`](./flows/oper_opsul_api_blitz_de_sms/definition.wdl.json) (`592191f7-47d9-f111-84e8-e4fade0322c2`).
  - Exclusão permanente da coluna `opsul_motorista_bloqueado` na tabela `opsul_blitzsms` no Microsoft Dataverse (`DELETE EntityDefinitions(LogicalName='opsul_blitzsms')/Attributes(LogicalName='opsul_motorista_bloqueado')`).

## [v1.1.0] — 2026-11-06
### Adicionado
- **Evidência Fotográfica Opcional nas Não Conformidades (Itens 01 a 05):**
  - Provisionamento de **5 colunas nativas de imagem (`Microsoft.Dynamics.CRM.ImageAttributeMetadata`)** na tabela `opsul_blitzsms` (`opsul_foto_item1` a `opsul_foto_item5`) com `CanStoreFullImage: true` e `MaxSizeInKB: 10240` (armazenamento binário no Azure Blob Storage gerenciado pelo Dataverse sem consumir limites de texto da tabela).
  - Componente de captura/upload opcional (`<input type="file" accept="image/*" capture="environment">`) dentro das gavetas de não conformidade dos 5 itens no formulário [`webresources/opsul_blitz_sms_app.html`](./webresources/opsul_blitz_sms_app.html), com redimensionamento e compressão em navegador via `<canvas>` (JPEG máx. `1280px`, ~120–250 KB) e miniatura instantânea.
  - Evolução do fluxo [`OPER_OPSUL - API Blitz de SMS (Sem Login)`](./flows/oper_opsul_api_blitz_de_sms/definition.wdl.json) (`592191f7-47d9-f111-84e8-e4fade0322c2`) com criação do registro via `CreateRecord` e upload binário das fotos em duas etapas via `UpdateEntityFileImageFieldContent` (`@base64ToBinary`).

## [v1.0.0] — 2026-11-05
### Adicionado
- Criação da solução relacional **`OPER_OPSUL`** (`e11a7dcc-45d9-f111-84e8-e4fade0322c2`) e do Publisher **`OPER_OPSUL Vibra Energia`** (`opsul_`) no ambiente **Cristian Ferreira Carlos** (`https://orgd15f46d4.crm2.dynamics.com`).
- Criação e publicação das **4 tabelas relacionais** no Dataverse:
  1. `opsul_base` (`opsul_bases`) — Catálogo com **204 Bases Operacionais** únicas classificadas por prefixo (`BA`, `RA`, `AR`, `AI`, `DE`, `BE`, `SEDE`, `GEI`, `CCPP`, `EPS`).
  2. `opsul_responsavel` (`opsul_responsavels`) — Catálogo com **372 Responsáveis pela Blitz** normalizados a partir da base histórica.
  3. `opsul_usuarioregional` (`opsul_usuarioregionals`) — Tabela dedicada aos gestores do Regional preparados para login SSO futuro (`wedson@vibraenergia.com.br` e `anasales@vibraenergia.com.br`).
  4. `opsul_blitzsms` (`opsul_blitzsmses`) — Tabela fato principal de inspeções **Blitz de SMS** com 26 colunas e relacionamentos `1:N` (`opsul_baseid` e `opsul_responsavelid`), populada com **3.761 registros históricos** migrados da lista SharePoint original.
- Desenvolvimento e publicação do **Portal e Formulário Web Sem Login** (`webresources/opsul_blitz_sms_app.html`) seguindo estritamente o Design System Oficial da Vibra Energia (`#004415`, `#268200`, `#FEDC00`, `#0000FF`), com:
  - Busca **Fuzzy** tolerante a erros de digitação, acentuação e subsequência nas 204 bases;
  - Memória inteligente de Responsável (*escreve o nome uma única vez e depois escolhe na lista*);
  - Validação obrigatória dos 5 itens críticos de SMS e decisão de bloqueio do motorista/CT.
- Provisionamento e ativação dos **2 Solution Flows anônimos (`triggerAuthenticationType: "All"`)**:
  - `OPER_OPSUL - Portal Web Blitz de SMS (Sem Login)` (`8bfaac34-48d9-f111-84e8-e4fade0322c2`)
  - `OPER_OPSUL - API Blitz de SMS (Sem Login)` (`592191f7-47d9-f111-84e8-e4fade0322c2`)
