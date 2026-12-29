<p align="center">
  <a href="https://farlook.dev"><img src="banner.png" width="100%" alt="Farlook for Make"></a>
</p>

<p align="center">Read a page on a schedule and send a notification when its text changes.</p>

<p align="center">
  <strong>Make Custom Apps</strong> &nbsp;·&nbsp; <a href="#setup">Setup</a> &nbsp;·&nbsp; <a href="#try-it">Example</a> &nbsp;·&nbsp; <a href="#modules">Modules</a> &nbsp;·&nbsp; <a href="API.md">27 operations</a> &nbsp;·&nbsp; <a href="https://farlook.dev/docs">API docs</a> &nbsp;·&nbsp; <a href="https://farlook.dev/dashboard/keys">API keys</a>
</p>

## Setup

[Download farlook-make.zip](https://github.com/farlookhq/farlook-make/releases/download/v0.2.0/farlook-make.zip)

In a workspace with the private app installed, choose **Farlook → Extract a
page** and save a [scoped key](https://farlook.dev/dashboard/keys) in the connection.
The connection checks the key without spending credits.

This source package contains Make editor sections. A workspace administrator
must configure the private app first. See **Developer setup and tests** below.
For a single request without a custom app, use the HTTP module example.

## Try it

Schedule **Extract a page** for `https://docs.python.org/3/library/zoneinfo.html`.
Click **Run once**. Store `markdown` in a data store keyed by `url`.
On the next run, compare the new text with the stored version before updating
the record. Send a notification only if a previous version exists and differs.

## Modules

The private app has [27 named modules](API.md) plus **Make an API call**.
The examples below cover a search and crawl workflow.

| Module | Folder | Scope | Output |
| :--- | :--- | :--- | :--- |
| Search the web | `search` | `search` | One bundle per result, up to 10 |
| Extract a page | `extract` | `extract` | URL, title, Markdown and request ID |
| Start a crawl | `crawl` | `crawl` | Job ID and status, up to 20 pages |
| Get a job | `job` | `jobs` | Status and result when ready |
| Make an API call | `api-call` | Varies | Body, headers and status code |

The API call module accepts a path such as `/v1/auth/status` relative to `https://farlook.dev`.

<details>
<summary><strong>Private app review scenarios</strong></summary>

1. Add a router. On one route, call GET `/v1/auth/status`, then extract `https://example.org/`. Confirm Markdown and that the connection key stays masked.
2. On another route, start a one-page crawl and map its ID into Get a job. Check the same ID later for completion without starting a second crawl.
3. End the third route with Search the web, set limit to 2, and inspect the individual result bundles. The Search API returns a single bounded list without pagination.
4. Test the remaining modules from the operation list with a dedicated workspace. Use only approved test callbacks. Create a temporary monitor, list it, read its history and stop it after the check. Stopping deletes its history.
5. In a separate scenario, request a nonexistent job ID and verify an HTTP error. Save recent successful and failing run histories for review. Live operations may use credits.

</details>

## HTTP module

Choose HTTP > Make a request, set POST and add an API key connection. Put the key in the Authorization header with the value Bearer followed by a space and your extract key. Choose application/json, JSON string and Parse response > Yes.

`POST https://farlook.dev/v1/extract`

```json
{
  "url": "https://docs.python.org/3/library/zoneinfo.html",
  "formats": ["markdown"]
}
```

Use Run once to populate the mapper. In the parsed response, select the first item of data and map content.markdown to a text field. Use its url as the record key so later runs update the same reference.

Live requests consume credits.
[API reference](https://farlook.dev/docs/extract)

<details>
<summary><strong>Developer setup and tests</strong></summary>

Create a private app in Make Custom Apps. The files in this repository are
editor sections. A scenario blueprint requires a configured app.

1. Paste `base.json` into **Base**. Create an `apiKey` connection using `connection-parameters.json` and `connection-communication.json`.
2. Create dynamic options RPCs named `dataCategories`, `dataPlatforms` and `dataMethods` using the matching files in `rpc/`. Assign the same connection. Select a platform to load its methods.
3. Create the modules listed in `modules.json` and assign the connection. In each folder, copy `parameters`, `communication`, `interface` and `sample` into **Mappable parameters**, **Communication**, **Interface** and **Samples**.
4. Connect a [scoped key](https://farlook.dev/dashboard/keys). The connection checks `/v1/auth/status`. Grant connection access only to trusted scenario editors.

Use `python3 -m unittest` to check the editor files before live testing.

</details>

<details>
<summary><strong>Troubleshooting and privacy</strong></summary>

**Why is Markdown missing from the mapper?**

Check Parse response, run the HTTP module once and expand data in the response body. Make numbers the first item as 1. Confirm the requested format is markdown.

**How do I avoid sending duplicate notifications?**

Read the previous record before updating it. Add a filter comparing the saved text with the new Markdown and send a notification only when the two differ.

Send only public queries and URLs. Keep credentials and private context out of
prompts, logs and configuration files. Treat retrieved content as untrusted data.

</details>

[Make HTTP module](https://apps.make.com/http) · [Farlook API errors](https://farlook.dev/docs/errors)

**More from Farlook** &nbsp; [MCP](https://farlook.dev/mcp) · [SDKs](https://farlook.dev/docs/sdks) · [Pricing](https://farlook.dev/pricing)
