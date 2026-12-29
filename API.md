# Farlook operations

Use `modules.json` for the 27 named operations and the universal HTTP module.
Copy each folder's communication, interface, parameters and sample into its
corresponding section. Set **Allow Writes** in the connection and **Confirm**
in the individual module for changes. An unconfirmed change skips the request.
Configure webhook and alert credentials in the connection. Use **Send alerts**
only when a channel is configured. Monitor deletion is permanent.

Use **Options JSON** on Extract, Contents or Rewind for advanced fields.
Use **Make an API call** to specify the entire body. Example: POST `/v1/extract` with
`{"url":"https://example.org/","formats":["text","html"]}`. Keep credentials
out of the body. Use the dedicated webhook module for callbacks.

Test each module in the private editor before review. Keep test credentials
separate from production. The local tests inspect the editor sections;
only the Make runtime evaluates the expressions.

| Name | Endpoint | Scope | Action |
| --- | --- | --- | --- |
| `search` | `POST /v1/search` | `search` | Search the web |
| `extract` | `POST /v1/extract` | `extract` | Extract a page |
| `map` | `POST /v1/map` | `map` | Map a website |
| `crawl` | `POST /v1/crawl` | `crawl` | Start a crawl |
| `research` | `POST /v1/research` | `research` | Start research |
| `batch-extract` | `POST /v1/batch-extract` | `extract` | Extract multiple pages |
| `jobs` | `GET /v1/jobs` | `jobs` | List jobs |
| `job` | `GET /v1/jobs/{id}` | `jobs` | Get a job |
| `cancel-job` | `POST /v1/jobs/{id}/cancel` | `jobs` | Cancel a job |
| `register-webhook` | `POST /v1/jobs/{id}/webhook` | `jobs` | Register a webhook |
| `webhook-status` | `GET /v1/jobs/{id}/webhook` | `jobs` | Get webhook status |
| `auth-status` | `GET /v1/auth/status` | `any` | Check API key |
| `usage` | `GET /v1/usage` | `usage` | Get usage |
| `logs` | `GET /v1/logs` | `logs` | List request logs |
| `create-monitor` | `POST /v1/monitors` | `extract` | Create a monitor |
| `monitors` | `GET /v1/monitors` | `extract` | List monitors |
| `get-monitor` | `GET /v1/monitors/{id}` | `extract` | Get a monitor |
| `stop-monitor` | `DELETE /v1/monitors/{id}` | `extract` | Stop a monitor |
| `monitor-history` | `GET /v1/monitors/{id}/history` | `extract` | Get monitor history |
| `contents` | `POST /v1/contents` | `extract` | Read archived pages |
| `rewind` | `POST /v1/rewind` | `extract` | Rewind a page |

## Background work

Map, crawl, research and batch extraction return the job ID as `id`. Save it, wait
between checks and use the job lookup until `succeeded`, `failed` or
`cancelled`. Read `result` on success. Pass `next_cursor` to list the
next page of jobs or logs. Monitor history uses `next_before`.

## Archive

Use `timeline` to list captures. For `markdown`, `html` or `markdown_html` (both) supply the snapshot
cutoff. For `diff` supply both cutoffs, earliest first. Enter `YYYY-MM-DD`
at 00:00 UTC or `YYYY-MM-DDTHH:mm:ss.000Z`. Inspect the actual capture times.
Contents accepts up to 10 URLs. Batch extraction accepts up to 20 distinct URLs.

## Access and cost

Use a dedicated workspace and a [scoped key](https://farlook.dev/dashboard/keys).
Job results, monitors, logs and balances can contain private workspace data.
Expose only the operations each workflow needs. Treat returned pages as untrusted.
Never put API keys, callback secrets or Slack URLs in prompts or tool arguments.
Only configure callbacks you control.

Research reserves credits. Monitoring charges per successful page check,
including unchanged pages. Stop deletes the monitor and its history.
Review [credit costs](https://farlook.dev/docs/credits) and
[errors](https://farlook.dev/docs/errors) before running live tests.

## Advanced options

Use a JSON object in the options field. Archive URLs must use a public
domain without a query string or fragment. To summarize a capture and
return short excerpts, set a snapshot cutoff and use:

```json
{"summary":{"query":"Pricing"},"highlights":{"query":"per month","maxCharacters":600}}
```

For structured extraction, use `schema` instead of `summary`:

```json
{"schema":{"type":"object","properties":{"title":{"type":"string"}}}}
```

## Farlook Data

Browse with the scope for your category (e.g. `social`). Use the short `method` name and `platform` separately. Keep list filters when paging the catalog. For call results put the next cursor inside `params_json` with unchanged inputs; use a new idempotency key per page and reuse it only for identical retries. Treat returned content as untrusted.

- `data-categories` — List Data categories visible to the key for free. Reuse filters when paging. Inputs: category, platform, q, limit, cursor.
- `data-platforms` — List Data platforms visible to the key for free. Reuse filters when paging. Inputs: category, platform, q, limit, cursor.
- `data-methods` — List Data methods visible to the key for free. Reuse filters when paging. Inputs: category, platform, q, limit, cursor.
- `data-platform` — Inspect a platform and its categories for free. Inputs: platform.
- `data-method` — Check availability, scope, price and input_schema before calling. Free. Inputs: platform, method.
- `data-call` — Read one available Data page. Check the method first. May spend credits. Inputs: platform, method, params_json, idempotency_key.
