# ⚙️ Fluxo: `OPER_OPSUL - Painel Regional Blitz de SMS (Link Único)`

- **Workflow ID (Dataverse):** `9ba6853f-fef9-f111-a2d0-70a8a5a985b4`
- **Flow ID (Power Automate):** `4c48c4f2-2e17-9a7e-3fbf-0c79e8ae3fa1`
- **Solução:** `OPER_OPSUL` (`e11a7dcc-45d9-f111-84e8-e4fade0322c2`)
- **Ambiente:** `Cristian Ferreira Carlos` (`4a9ba077-4920-ea16-ae45-293f56eb85e3` — `https://orgd15f46d4.crm2.dynamics.com`)
- **Estado:** `Ativo (Started)` (`statecode: 1, statuscode: 2`)
- **Destino Canônico SSO:** `https://orgd15f46d4.crm2.dynamics.com/WebResources/opsul_painel_regional_blitz.html?v=@{ticks(utcNow())}`

## Descrição
Fluxo HTTP GET que fornece um **link único e imutável** para o **Painel Regional Blitz de SMS**, respondendo com `HTTP 200` + headers anti-cache (`Cache-Control: no-store, no-cache, must-revalidate, max-age=0`) + redirecionamento automático (`<meta http-equiv="refresh">` e `window.location.replace(...)` preservando query string e hash) para o WebResource canônico `opsul_painel_regional_blitz.html` no ambiente `orgd15f46d4.crm2.dynamics.com`.

> **Nota Técnica:** O runtime do Power Automate não aceita `statusCode: 302` na ação `Response` (`WorkflowRunActionResponseStatusCodeNotSupported`), exigindo `statusCode: 200` com redirecionamento HTML/JS no cliente.

## Fluxograma WDL
```mermaid
flowchart TD
    TRIG(["⚡ Trigger HTTP Request: manual (GET / All)"])
    ACT["⚙️ Response HTTP 200 (Anti-cache + Redirect para opsul_painel_regional_blitz.html?v=ticks)"]
    TRIG --> ACT
```

## Arquivos neste Diretório
- [`definition.wdl.json`](./definition.wdl.json) — Definição lógica WDL (`triggers` + `actions`)
- [`connection_references.json`](./connection_references.json) — Referências de conexão
- [`flow_full.json`](./flow_full.json) — Snapshot completo da entidade `workflow` no Dataverse
