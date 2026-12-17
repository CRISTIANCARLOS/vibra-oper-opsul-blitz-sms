# Consolidação Canônica & Desacoplamento Total do `org3359db9c` (2026-12-17)

**Data:** 2026-12-17  
**Escopo:** Eliminação das últimas dependências do ambiente `Petrobras Distribuidora S/A (default)` (`https://org3359db9c.crm.dynamics.com`, em processo de desativação), consolidação definitiva de URLs canônicas sem sufixo `_vN` no ambiente `Cristian Ferreira Carlos` (`https://orgd15f46d4.crm2.dynamics.com`, perfil `Administrador do Sistema`), correção de link 404 no alerta do Teams da Blitz e fechamento de 100% da cobertura RBAC no `orgd15f46d4`.

---

## 1. Causa Raiz Resolvida
No ambiente Default (`org3359db9c`), a conta operacional possui apenas `prvCreateWebResource` e `prvReadWebResource` (`prvWriteWebResource = NONE`, `prvDeleteWebResource = NONE`), o que obrigava a criar novos arquivos a cada ajuste (`v1..v6` no Painel Blitz, `v1..v15` no Estoque EPI, `v1..v5` na Assinatura EPI), confundindo usuários com múltiplos links ativos.

No ambiente **`orgd15f46d4.crm2.dynamics.com`**, a conta é **`Administrador do Sistema`** com permissão total de `PATCH` + `PublishXml`. A partir desta entrega, o padrão oficial passa a ser **WebResource canônico único (sem `_vN`)** + **Fluxo Redirecionador HTTP GET anti-cache (`?v=@{ticks(utcNow())}`)**.

---

## 2. Backup Pré-Alteração
Snapshot integral salvo localmente em `_backup_migracao_2026-12-17/` (fora do Git) contendo os 5 fluxos (`clientdata`) e 6 WebResources antes de qualquer alteração.

---

## 3. Entregas Executadas

### 3.1. `OPER_OPSUL` — Painel Regional Blitz, Portal & Alerta Teams
| Componente | Ambiente | ID | Ação Executada |
| :--- | :--- | :--- | :--- |
| **`opsul_painel_regional_blitz.html`** | `orgd15f46d4` | `1811d017-fef9-f111-a2d0-70a8a5a985b4` | Criado como WebResource canônico único (baseado na `v6` homologada `sha=771b07bd595d`) na solução `OPER_OPSUL`. |
| **`opsul_painel_regional_blitz_v6.html`** | `orgd15f46d4` | `3c3db97a-e6f3-f111-a5eb-7ced8da84e70` | Convertido em roteador fino (`window.location.replace`) para `opsul_painel_regional_blitz.html`. |
| **`opsul_blitz_sms_app.html`** | `orgd15f46d4` | `246bf32a-48d9-f111-84e8-e4fade0322c2` | Convertido em roteador fino para `opsul_blitz_sms_app_v5.html` (removidas referências a `org3359db9c` e `v4`). |
| **`OPER_OPSUL - Painel Regional Blitz de SMS (Link Único)`** | `orgd15f46d4` | `9ba6853f-fef9-f111-a2d0-70a8a5a985b4` / Flow `4c48c4f2-2e17-9a7e-3fbf-0c79e8ae3fa1` | Criado e ativado (`state=1, status=2`) redirecionando com headers anti-cache para `opsul_painel_regional_blitz.html?v=@{ticks(utcNow())}`. |
| **`OPER_OPSUL - Alerta de Desvio Blitz de SMS no Teams (BAERI)`** | `org165415fc` | `d5c4bed7-10da-f111-84e8-000d3a8cdf8c` | Corrigido link 404 de `opsul_blitz_sms_app_v4.html` para `opsul_blitz_sms_app_v5.html`. |

### 3.2. `ESM_EPI` — Migração Completa (Repositório `vibra-esm-estoque-epi`)
| Componente | Ambiente | ID | Ação Executada |
| :--- | :--- | :--- | :--- |
| **`sst_esm_assinar_ficha.html`** | `orgd15f46d4` | `2b139310-fef9-f111-a2d0-70a8a5a985b4` | Migrado da `v5` do `org3359db9c` como WebResource canônico na solução `Governanca_SST_Relacional`. |
| **`sst_esm_estoque_epi_app.html`** | `orgd15f46d4` | `2f139310-fef9-f111-a2d0-70a8a5a985b4` | Migrado da `v15` com `SIGN_BASE_URL` apontando para `orgd15f46d4/.../sst_esm_assinar_ficha.html`. |
| **`sst_esm_estoque_epi_app_v1.html`** | `orgd15f46d4` | `c7dd10d3-56f5-f111-a5ed-70a8a5a985b4` | Convertido em roteador fino para `sst_esm_estoque_epi_app.html`. |
| **`ESM_EPI - Portal Web Controle de Estoque (Com Login)`** | `orgd15f46d4` | `cadd10d3-56f5-f111-a5ed-70a8a5a985b4` | Atualizado para `orgd15f46d4/.../sst_esm_estoque_epi_app.html?v=@{ticks(utcNow())}`. |
| **`ESM_EPI - API Fichas e Assinatura SSO (BAERI)`** | `orgd15f46d4` | `d69fc663-7af5-f111-a5ed-70a8a5a985b4` | Atualizado para `orgd15f46d4/.../sst_esm_assinar_ficha.html`. |
| **`ESM_EPI - Lembrete Diário Fichas Pendentes SSO (BAERI)`** | `orgd15f46d4` | `0e187934-80f5-f111-a2cd-7ced8da91fb4` | Atualizado para `orgd15f46d4/.../sst_esm_assinar_ficha.html`. |
| **`ESM_EPI - Relay SharePoint e Teams (BAERI)`** | `org165415fc` | `4eef93da-81f5-f111-a5ec-3833c5e7c6b5` | Atualizado de `org3359db9c/.../v4` para `orgd15f46d4/.../sst_esm_assinar_ficha.html`. |

### 3.3. `CIPA NR-05/NR-20` & Cobertura RBAC (`orgd15f46d4`)
- **`opsul_inspecao_nr5_nr20_cipa_app.html`** (`d161943f-02e4-f111-84e8-70a8a5a985b4`): removidas as 2 referências legadas a `org3359db9c`, publicadas via `PublishXml` e sincronizadas em `vibra-oper-opsul-inspecao-nr20-cipa`.
- **RBAC (`orgd15f46d4`):** atribuído papel direto **`Salesperson`** (`c42b4713-e26c-47da-877f-7bb7e41b3f46`) para os **62 usuários ativos** `@vibraenergia.com.br` que ainda estavam sem papel direto em `systemuserroles_association`. Os 5 e-mails ausentes das tabelas legadas retornaram `404` no Entra ID.

---

## 4. Verificação Pós-Execução (Evidências)
- **Fluxos ativos apontando para `org3359db9c`:** `0` de `41` em `orgd15f46d4` e `0` de `60` em `org165415fc`.
- **WebResources em `orgd15f46d4` (`17` auditados):** `0` URLs ativas de `org3359db9c` (apenas comentário histórico em `aud_auditoria_obras_app_v4.html`).
- **Teste HTTP GET ao vivo no Fluxo Link Único do Painel Regional:** `HTTP 200` com redirecionamento para `opsul_painel_regional_blitz.html` e headers anti-cache.
- **RBAC pós-ajuste:** `0` usuários ativos `@vibraenergia.com.br` sem papel direto em `orgd15f46d4`.
