# 🛡️ Solução Relacional `OPER_OPSUL` — Blitz de SMS & Portal Web (Login Corporativo Vibra SSO + Alerta Teams BAERI)

> **Repositório Oficial Versionado (`v1.9.0`)** — Banco de Dados Relacional `OPER_OPSUL` no Microsoft Dataverse (4 tabelas relacionais, **4.434+ registros**, **204 bases operacionais**, **422 responsáveis** e tabela de **Usuários do Regional para SSO**) + Aplicativo Web e **Painel Regional Canônico** hospedados no ambiente **`Cristian Ferreira Carlos` (`orgd15f46d4.crm2.dynamics.com`)** com **Login Corporativo Individual Obrigatório Vibra Energia (`@vibraenergia.com.br` via Microsoft Entra ID / Dataverse SSO)**, Design System Vibra Energia, Busca Fuzzy, Evidência Fotográfica Nativa e **Alerta Automático de Desvios no Microsoft Teams para a unidade `BAERI` (grupo `Blitz SSMA BAERI`)**.

- **Ambiente Power Platform (Portal Web SSO, Painel Regional, Dados & Fluxos):** `Cristian Ferreira Carlos` (`4a9ba077-4920-ea16-ae45-293f56eb85e3` — `https://orgd15f46d4.crm2.dynamics.com`) — Solução `OPER_OPSUL` (`e11a7dcc-45d9-f111-84e8-e4fade0322c2`)
- **Ambiente Power Platform (Relay Microsoft Teams):** `autoBR@x - Desenvolvimento` (`898c553e-12ff-e6c6-8b11-bc7586165a03` — `https://org165415fc.crm.dynamics.com`)
- **Publisher:** `OPER_OPSUL Vibra Energia` (prefixo `opsul`)
- **Grupo Microsoft Teams (`BAERI`):** **`Blitz SSMA BAERI`** (`19:063ca6b11e714dc8b17d26e11c0ebd40@thread.v2`)
- **Link Oficial do Formulário (SSO `@vibraenergia.com.br`):** [Abrir Aplicativo Blitz de SMS v5 — OPER_OPSUL](https://orgd15f46d4.crm2.dynamics.com/WebResources/opsul_blitz_sms_app_v5.html)
- **Link Canônico do Painel Regional (SSO `@vibraenergia.com.br`):** [Abrir Painel Regional Blitz de SMS](https://orgd15f46d4.crm2.dynamics.com/WebResources/opsul_painel_regional_blitz.html)
- **Fluxo Link Único do Painel Regional (Anti-cache):** `OPER_OPSUL - Painel Regional Blitz de SMS (Link Único)` (`9ba6853f-fef9-f111-a2d0-70a8a5a985b4` / [`flows/oper_opsul_painel_regional_blitz_link_unico/`](./flows/oper_opsul_painel_regional_blitz_link_unico/README.md))
- **Link de Redirecionamento Automático (`Portal Flow -> SSO Vibra`):** [Redirecionador Portal OPER_OPSUL](https://4a9ba0774920ea16ae45293f56eb85.e3.environment.api.powerplatform.com:443/powerautomate/automations/direct/cu/28/workflows/22bf8a38645945cea776aadeb945e1e9/triggers/manual/paths/invoke?api-version=1&sp=%2Ftriggers%2Fmanual%2Frun&sv=1.0&sig=lX9gzbxvImHj0A29PSf5YqK96YoU56w9VuQSGBCsEQo)

---

## 1. Arquitetura da Solução `OPER_OPSUL` (`v1.9.0`)

```mermaid
flowchart LR
    subgraph Frontend["📱 Camada de Apresentação (Login Corporativo Individual Vibra SSO)"]
        SSO["Login Corporativo Vibra SSO
(/api/data/v9.2/WhoAmI)"]
        APP["Web Resource Blitz de SMS
(Design Vibra #004415 / #268200 / #FEDC00)"]
        FZ["Busca Fuzzy de Base
(204 Siglas Operacionais)"]
        RESP_MEM["Responsável Bloqueado no Login SSO
(Normalizado contra Catálogo de 372 Nomes)"]
        FOTO["Evidência Fotográfica Opcional
(Compressão Canvas JPEG 1280px)"]
    end

    subgraph PA["⚙️ Power Automate (Cloud Flows)"]
        F_PORTAL["OPER_OPSUL - Portal Web Blitz de SMS
(Redirecionador para SSO Vibra)"]
        F_API["OPER_OPSUL - API Blitz de SMS
(CreateRecord + Upload Fotos + Regra Desvio)"]
        F_TEAMS["OPER_OPSUL - Alerta de Desvio Blitz no Teams
(PostCardToConversation Sem Botões)"]
    end

    subgraph TEAMS["💬 Microsoft Teams"]
        GRP_BAERI["Grupo: Blitz SSMA BAERI
(19:063ca6b11e714dc8b17d26e11c0ebd40@thread.v2)"]
    end

    subgraph DV["🗄️ Solução Relacional OPER_OPSUL (Dataverse SQL + Blob Storage)"]
        T_BLITZ[("opsul_blitzsms
3.761 Registros + 5 Colunas ImageType")]
        T_BASE[("opsul_base
204 Bases + Config Alerta Teams")]
        T_RESP[("opsul_responsavel
372 Responsáveis")]
        T_REG[("opsul_usuarioregional
2 Gestores SSO Regional")]
        T_BASE -->|"1:N (opsul_baseid)"| T_BLITZ
        T_RESP -->|"1:N (opsul_responsavelid)"| T_BLITZ
    end

    F_PORTAL -->|"Redireciona"| SSO
    SSO --> APP
    APP --> F_API
    F_API --> T_BLITZ
    F_API --> T_BASE
    F_API -->|"Se Base=BAERI e >=1 Desvio"| F_TEAMS
    F_TEAMS -->|"Aviso Adaptive Card"| GRP_BAERI
```

> **Responsável Vinculado ao Login Corporativo Individual (100% Compatível com o Banco Atual):** Cada usuário faz a Blitz autenticado em seu próprio login corporativo da Vibra Energia (`@vibraenergia.com.br` via SSO no ambiente `Cristian Ferreira Carlos` — `orgd15f46d4.crm2.dynamics.com`). O aplicativo valida `WhoAmI` + `systemusers` (`internalemailaddress` e `domainname`), bloqueia contas convidadas (`#EXT#`) ou de outros domínios e envia `opsul_responsavel_nome` e `opsul_responsavel_email` para `opsul_blitzsms` sem qualquer alteração no banco de dados atual.
>
> **Busca Inteligente Fuzzy de Transportadora (Unificação de Variações para o Dashboard Power BI):** O campo **Transportadora** utiliza um Combobox inteligente com motor **Fuzzy (regras canônicas `CANONICAL_TRANSP_RULES`, Distância de Levenshtein e remoção de sufixos societários `LTDA`, `SA`, `TRANSPORTADORA`, `TRANSPORTES`)** sobre o catálogo de **383 transportadoras canônicas** unificadas a partir de 1.367 variações históricas (ex.: `TRANSPORTADORA NICHELE LTDA` -> **`NICHELE TRANSPORTES`**, `ADEMIR TRANSPORTES` -> **`ADEMIR TRANSPORTES`**, `DALCOQUIO` -> **`DALÇOQUIO`**), mantendo o Dashboard Power BI (`Power Bi - Blitz SMS`) 100% íntegro e sem fragmentação de nomes.
>
> **Alerta Automático de Desvios no Teams (`BAERI`):** Sempre que uma Blitz na **`BAERI`** (`opsul_alerta_teams_ativo = true`) registrar **1 ou mais desvios** no checklist (Itens 01 a 05), um card informativo (**sem botões de ação**) é publicado automaticamente no grupo **`Blitz SSMA BAERI`** do Microsoft Teams.

---

## 2. Inventário de Tabelas Relacionais na Solução `OPER_OPSUL` (4)

| Tabela (`LogicalName`) | `EntitySetName` | Registros | Papel na Arquitetura | Schema & Dados |
| :--- | :--- | :---: | :--- | :--- |
| **`opsul_blitzsms`** | `opsul_blitzsmses` | **3.761** | Tabela fato principal de inspeções Blitz de SMS (25 atributos + 5 colunas `ImageType` 10 MB para fotos de NC + 2 lookups 1:N) | [`schema/oper_opsul_entities_metadata.json`](./schema/oper_opsul_entities_metadata.json) |
| **`opsul_base`** | `opsul_bases` | **204** | Dimensão de Bases Operacionais (`BA`, `RA`, `AR`, `AI`, `DE`, `BE`, `SEDE`, `GEI`, `CCPP`, `EPS`) + parametrização de alertas no Teams (`opsul_alerta_teams_ativo`, `opsul_destinatarios_teams` — ativa em `BAERI`) | [`schema/bases_catalogo_204.json`](./schema/bases_catalogo_204.json) |
| **`opsul_responsavel`** | `opsul_responsavels` | **372** | Dimensão histórica de Responsáveis pela Blitz preservada intacta e utilizada para normalização automática do usuário autenticado via SSO | [`schema/oper_opsul_entities_metadata.json`](./schema/oper_opsul_entities_metadata.json) |
| **`opsul_usuarioregional`** | `opsul_usuarioregionals` | **2** | Usuários do Regional OPSUL (`wedson@vibraenergia.com.br` e `anasales@vibraenergia.com.br`) preparados para login SSO em solução futura | [`schema/usuarios_regionais_sso.json`](./schema/usuarios_regionais_sso.json) |

---

## 3. Inventário de Fluxos e Recursos Web Ativos (6)

| Componente | Tipo | ID no Dataverse | Ambiente / Canal | Código-Fonte |
| :--- | :--- | :--- | :---: | :--- |
| **`opsul_painel_regional_blitz.html`** | Dataverse Web Resource Canônico (HTML) | `1811d017-fef9-f111-a2d0-70a8a5a985b4` *(alias `_v6`: `3c3db97a`)* | **`orgd15f46d4` • SSO `@vibraenergia.com.br`** | [`webresources/opsul_painel_regional_blitz.html`](./webresources/opsul_painel_regional_blitz.html) |
| **`opsul_blitz_sms_app_v5.html`** *(alias `opsul_blitz_sms_app.html`)* | Dataverse Web Resource (HTML) | `3a3db97a-e6f3-f111-a5eb-7ced8da84e70` *(alias: `246bf32a`)* | **`orgd15f46d4` • SSO `@vibraenergia.com.br`** | [`webresources/opsul_blitz_sms_app.html`](./webresources/opsul_blitz_sms_app.html) |
| **OPER_OPSUL - Painel Regional Blitz de SMS (Link Único)** | Solution Cloud Flow (`4c48c4f2-2e17-9a7e-3fbf-0c79e8ae3fa1`) | `9ba6853f-fef9-f111-a2d0-70a8a5a985b4` | Redirecionador anti-cache para `opsul_painel_regional_blitz.html` | [`flows/oper_opsul_painel_regional_blitz_link_unico/`](./flows/oper_opsul_painel_regional_blitz_link_unico/README.md) |
| **OPER_OPSUL - Portal Web Blitz de SMS (Com Login)** | Solution Cloud Flow (`38abac2b-332e-58e2-31ea-7e092597d2d7`) | `8bfaac34-48d9-f111-84e8-e4fade0322c2` | Redirecionador automático para `orgd15f46d4/.../opsul_blitz_sms_app_v5.html` | [`flows/oper_opsul_portal_web_blitz_de_sms/`](./flows/oper_opsul_portal_web_blitz_de_sms/README.md) |
| **OPER_OPSUL - API Blitz de SMS (Com Login)** | Solution Cloud Flow (`b87fe08f-7468-d714-b802-4abe9f42cc51`) | `592191f7-47d9-f111-84e8-e4fade0322c2` | Endpoint POST (`CreateRecord` + Fotos + Disparo Alerta Teams) | [`flows/oper_opsul_api_blitz_de_sms/`](./flows/oper_opsul_api_blitz_de_sms/README.md) |
| **OPER_OPSUL - Alerta de Desvio Blitz de SMS no Teams (BAERI)** | Cloud Flow (`898c553e`) | `d5c4bed7-10da-f111-84e8-000d3a8cdf8c` | `shared_teams` -> Grupo **`Blitz SSMA BAERI`** (`19:063ca6b11e714dc8b17d26e11c0ebd40@thread.v2`) | [`flows/oper_opsul_alerta_desvio_blitz_teams_baeri/`](./flows/oper_opsul_alerta_desvio_blitz_teams_baeri/README.md) |

> **Padrão de Publicação no `orgd15f46d4.crm2.dynamics.com`:** Como a conta operacional possui perfil `Administrador do Sistema` no `orgd15f46d4`, atualizações futuras devem sobrescrever diretamente (`PATCH` + `PublishXml`) os WebResources canônicos (sem criar `_v2`, `_v7`, etc.). Veja o histórico completo em [`docs/CONSOLIDACAO_CANONICA_E_DESLIGAMENTO_ORG3359DB9C_2026-12-17.md`](./docs/CONSOLIDACAO_CANONICA_E_DESLIGAMENTO_ORG3359DB9C_2026-12-17.md).

---

## 4. Estrutura do Repositório

```text
vibra-oper-opsul-blitz-sms/
├── README.md                                     # Visão geral executiva e inventário da solução OPER_OPSUL
├── CHANGELOG.md                                  # Histórico de releases
├── docs/
│   ├── ARQUITETURA_E_MODELO_RELACIONAL.md                              # DER completo, especificações das 4 tabelas e Design System Vibra
│   ├── MIGRACAO_AMBIENTE_ORGD15F46D4_2026-12-09.md                     # Migração inicial de org3359db9c para orgd15f46d4 + RBAC
│   └── CONSOLIDACAO_CANONICA_E_DESLIGAMENTO_ORG3359DB9C_2026-12-17.md  # Consolidação canônica (Painel Blitz, ESM_EPI, CIPA e RBAC)
├── schema/
│   ├── oper_opsul_entities_metadata.json                               # Manifesto do modelo relacional no Dataverse
│   ├── bases_catalogo_204.json                                         # Catálogo completo das 204 Bases Operacionais
│   └── usuarios_regionais_sso.json                                     # Usuários do Regional OPSUL (SSO)
├── webresources/
│   ├── opsul_blitz_sms_app.html                                        # Roteador limpo -> opsul_blitz_sms_app_v5.html (orgd15f46d4)
│   └── opsul_painel_regional_blitz.html                                # Painel Regional Blitz de SMS Canônico (SSO Vibra, sem _vN)
├── flows/
│   ├── oper_opsul_painel_regional_blitz_link_unico/                    # Flow HTTP GET anti-cache (Link Único do Painel Regional)
│   ├── oper_opsul_portal_web_blitz_de_sms/                             # Flow HTTP GET que redireciona para o Web Resource SSO
│   ├── oper_opsul_api_blitz_de_sms/                                    # Flow HTTP POST que grava a Blitz, fotos e aciona o alerta de desvios
│   └── oper_opsul_alerta_desvio_blitz_teams_baeri/                     # Flow que envia o card informativo ao grupo Blitz SSMA BAERI no Teams
└── scripts/
    ├── create_oper_opsul_schema.py               # Provisiona Publisher, Solução OPER_OPSUL e as 4 tabelas relacionais
    ├── seed_and_migrate_oper_opsul.py            # Popula dimensões e migra os 3.761 registros do SharePoint
    ├── build_app_html.py                         # Gera o pacote HTML5 com catálogos embutidos e Design System Vibra
    ├── deploy_portal_and_webresource.py          # Publica WebResource e ativa os fluxos no Power Platform
    └── export_from_powerplatform.py              # Sincroniza definições a partir do ambiente Dataverse
```
