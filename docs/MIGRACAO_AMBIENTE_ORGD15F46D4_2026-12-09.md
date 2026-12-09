# Migração de Ambiente — Desligamento do `org3359db9c` (Default) para `orgd15f46d4` (`Cristian Ferreira Carlos`)

**Data:** 2026-12-09  
**Escopo:** Desacoplamento completo de portais WebResources, busca de pessoas, fluxos Power Automate e scripts Python do ambiente `Petrobras Distribuidora S/A (default)` (`Default-809f94a6-0477-4390-b86e-eab14c5493a7` / `https://org3359db9c.crm.dynamics.com`) em preparação para a desativação do ambiente default, consolidando hospedagem SSO e banco de dados no ambiente `Cristian Ferreira Carlos` (`4a9ba077-4920-ea16-ae45-293f56eb85e3` / `https://orgd15f46d4.crm2.dynamics.com`).

---

## 1. Backup Integral do Ambiente Default (`org3359db9c`)

Antes de qualquer alteração em produção, foram exportados todos os **23 WebResources HTML unmanaged** de `org3359db9c.crm.dynamics.com` + manifesto `_manifest.csv` para backup local (`_backup_org3359db9c_2026-12-09/`), além dos snapshots das definições dos fluxos API (`AUD_OBRAS` e `NR-20 CIPA`).

---

## 2. Desacoplamento de Busca de Pessoas (`/api/data/v9.2/systemusers`)

Para eliminar a dependência de leitura do diretório corporativo via `/api/data/v9.2/systemusers` do ambiente default:

1. **`vibra-auditoria-periodica-obras` (`aud_obras_api_auditoria_periodica` / `bc20bd3d-417a-7328-32a2-045a0c7334e8`):**
   - Adicionada rota `Cond_Mode_Search_Users` (`mode == "search_users"`) utilizando o conector **Office 365 Users** (`shared_office365users`, operação `SearchUserV2`, conexão `5c288144-5ffe-45e7-a1a5-b4376913a1e9`), filtrando usuários `@vibraenergia.com.br` e retornando lista normalizada.
   - `webresources/aud_auditoria_obras_app_v4.html` atualizado com busca sob demanda (`scheduleVibraDirectorySearch` / `searchVibraDirectoryUsers`) via `FLOW_API_URL` (`mode: "search_users"`) e fallback `/api/data/v9.2/aadusers`.
2. **`vibra-oper-opsul-inspecao-nr20-cipa` (`oper_opsul_api_inspecao_nr5_nr20` / `f692fe5a-4083-33bc-20b5-31c5b90ff136`):**
   - Adicionada a mesma rota `Cond_Mode_Search_Users` (`Office 365 Users` / `SearchUserV2`).
   - `webresources/opsul_inspecao_nr5_nr20_cipa_anual_app.html` e `scripts/build_nr20_app_html.py` atualizados para `searchLiveDataverseUsers(rawQuery)` via `FLOW_API_URL` (`search_users`) com fallback `/api/data/v9.2/aadusers`.
3. **`vibra-sisso-investigacao-acidentes` (`scripts/sync_petrobras_employees_and_lotacoes.py`):**
   - Substituída `extract_employees_and_enrich(petro_token, graph_token)` por `extract_employees_from_graph(graph_token)` consultando diretamente `https://graph.microsoft.com/v1.0/users`.

---

## 3. Migração de WebResources HTML para `orgd15f46d4.crm2.dynamics.com`

Todos os **8 WebResources HTML ativos** foram publicados e compilados (`PublishXml` HTTP 204) em `https://orgd15f46d4.crm2.dynamics.com/WebResources/<nome>`, com `OFFICIAL_SSO_URL`, `btnAuthRedirect` e validações de hostname apontando para `orgd15f46d4.crm2.dynamics.com`:

| WebResource | Repositório |
| :--- | :--- |
| `opsul_blitz_sms_app.html` | `vibra-oper-opsul-blitz-sms` |
| `opsul_blitz_sms_app_v5.html` | `vibra-oper-opsul-blitz-sms` |
| `opsul_blitz_sms_painel_v6.html` | `vibra-oper-opsul-blitz-sms` |
| `aud_auditoria_obras_app_v4.html` | `vibra-auditoria-periodica-obras` |
| `opsul_inspecao_nr5_nr20_cipa_anual_app.html` | `vibra-oper-opsul-inspecao-nr20-cipa` |
| `opsul_painel_nr5_nr20_cipa.html` | `vibra-oper-opsul-inspecao-nr20-cipa` |
| `opsul_inspecao_equipamentos_app.html` | `vibra-oper-opsul-inspecao-equipamentos` |
| `opsul_sisso_investigacao_acidentes_v1.html` | `vibra-sisso-investigacao-acidentes` |

---

## 4. Atualização dos 9 Fluxos Power Automate Dependentes

Todos os fluxos que redirecionavam ou enviavam links para `org3359db9c.crm.dynamics.com` foram migrados para `orgd15f46d4.crm2.dynamics.com` e sincronizados nos respectivos repositórios Git:

- **Ambiente `Cristian Ferreira Carlos` (`4a9ba077-4920-ea16-ae45-293f56eb85e3`):**
  1. `OPER_OPSUL - Portal Web Blitz de SMS (Com Login)` (`38abac2b-332e-58e2-31ea-7e092597d2d7`)
  2. `AUD_OBRAS - Portal Web Auditoria Periódica (Com Login)` (`4859741f-44c4-a74e-e1de-95ad4f3e8139`)
  3. `OPER_OPSUL - Portal Web Inspeção NR-05 e NR-20 (SSO Vibra)` (`b163ea60-af01-7971-31cb-5cf05b54489e`)
  4. `OPER_OPSUL - Lembrete Semanal de Inspeção NR-05 e NR-20 (CIPA BAERI - Sem Gerente)` (`f53f3929-223e-3b5a-baae-f03eb9d684c0`)
  5. `OPER_OPSUL - Portal Web Inspeção de Equipamentos SCI e SMS (SSO Vibra)` (`c92774b2-208b-5b89-c3fb-b0e6f2932a94`)
  6. `OPER_OPSUL - Lembrete Semanal de Inspeção de Equipamentos SCI e SMS` (`29de5c98-b5de-62ce-1fce-7203b62c62bc`)
- **Ambiente `autoBR@x - Desenvolvimento` (`898c553e-12ff-e6c6-8b11-bc7586165a03`):**
  - 4 fluxos de alerta/redirecionamento atualizados para `orgd15f46d4.crm2.dynamics.com`.

---

## 5. Provisionamento de Usuários e RBAC no `orgd15f46d4.crm2.dynamics.com`

Como o ambiente `orgd15f46d4` exige provisionamento explícito (`BAP addUser`) e atribuição de papel de segurança (`Salesperson` — `c42b4713-e26c-47da-877f-7bb7e41b3f46`) para acesso SSO aos WebResources, foram provisionados em ondas:

| Onda | Origem dos Usuários | Provisionados | Papel `Salesperson` |
| :--- | :--- | :---: | :---: |
| 1 | Tabelas Dataverse (`opsul_responsavels`, `opsul_usuarioregionals`, `sst_colaboradors`) | 58 | 58/58 |
| 2 | 3 listas nominais do Microsoft Teams (34 colaboradores/gestores) | 13 novos | 13/13 |
| 3 | Histórico completo de 4.328 Blitz (`opsul_blitzsmses`) em 10 bases (colaboradores ativos no Entra ID) | 76 novos | 76/76 |
| 4 | Varredura completa da **BAERI** (`officeLocation: BAERI`, `department: Base Barueri`, grupos `BAERI` / `BR BAERI` / `GG_BR11_GopBaeri_C`) | 16 novos | 16/16 |

- **Total final de usuários ativos `@vibraenergia.com.br` em `orgd15f46d4.crm2.dynamics.com`:** **229** (todos **229/229** verificados com papel de segurança atribuído).
- **Cobertura ESM - Gestão de EPIs (`0e7e0134-3c46-4c5c-b592-f0db756090ed`):** 18/18 usuários com permissão do app e 36/36 colaboradores efetivos com e-mail `@vibraenergia.com.br` da `VIBRA ENERGIA - BAERI` (`sst_colaboradors`) validados como ativos com acesso no `orgd15f46d4`.
