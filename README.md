# Axe-core Accessibility Checker

Scan any web page for accessibility issues with [axe-core](https://github.com/dequelabs/axe-core), the industry-standard accessibility testing engine used by Google, Microsoft, and the W3C. The Actor loads the page in headless Chrome, runs the full axe-core rule set (WCAG 2.0 / 2.1 / 2.2 A & AA), and stores a structured report in the Apify dataset.

## Features

- **Full axe-core rule set** — WCAG 2.0/2.1/2.2 A & AA rules plus best practices
- **Structured violations** — each violation includes impact (`minor` / `moderate` / `serious` / `critical`), description, help link, and the exact HTML elements that fail
- **Pass and incomplete counts** — a quick health score for the page
- **Graceful error handling** — if a page cannot be loaded or scanned, the run still completes and returns a `FAILED` record with the error message instead of crashing
- **60-second timeouts** — page load and script execution are bounded, so runs never hang

## How it works

`Input URL` → `headless Chrome loads the page` → `axe-core injected and executed` → `structured report pushed to dataset`

## Input

| Field | Type | Required | Default | Description |
| ----- | ---- | -------- | ------- | ----------- |
| `url` | string | Yes | `https://www.eett.gr` | Full URL of the page to scan. The `https://` prefix is added automatically if missing. |

## Usage

### Apify Console

Open the [Actor in Apify Console](https://console.apify.com/actors), keep the prefilled URL (or enter your own), and click **Start**. Results appear in the **Output** tab as a table and in the **Dataset**.

### Node.js

```js
import { ApifyClient } from 'apify-client';

const client = new ApifyClient({ token: 'YOUR_APIFY_TOKEN' });

// Run the Actor and wait for it to finish
const run = await client.actor('mpelas/axe-core-accessibility-checker').call({
    url: 'https://example.com',
});

// Fetch the results
const items = await client.dataset(run.defaultDatasetId).listItems();
console.log(items.items);
```

### Python

```python
from apify_client import ApifyClient

client = ApifyClient('YOUR_APIFY_TOKEN')

run = client.actor('mpelas/axe-core-accessibility-checker').call(
    run_input={'url': 'https://example.com'}
)

items = client.dataset(run['defaultDatasetId']).list_items().items
for item in items:
    print(item['url'], item['status'], item['violationsCount'])
```

### cURL

```bash
curl -X POST "https://api.apify.com/v2/acts/mpelas~axe-core-accessibility-checker/run-sync-get-dataset-items?token=YOUR_APIFY_TOKEN" \
     -H "Content-Type: application/json" \
     -d '{ "url": "https://example.com" }'
```

## Output

One dataset item is stored per scanned URL:

<details>
<summary>Example output item (click to expand)</summary>

```json
{
  "url": "https://www.eett.gr",
  "testedAt": "2026-12-26T11:05:50.409732+00:00",
  "status": "SUCCEEDED",
  "violationsCount": 13,
  "passesCount": 31,
  "incompleteCount": 1,
  "violations": [
    {
      "id": "aria-allowed-role",
      "impact": "minor",
      "description": "Ensures role attribute has an allowed value",
      "help": "Elements must only use allowed ARIA roles",
      "helpUrl": "https://dequeuniversity.com/rules/axe/4.10/aria-allowed-role",
      "tags": ["cat.aria", "wcag2a", "wcag131"],
      "nodes": [
        {
          "target": ["#main-header"],
          "html": "<header role=\"banner\">...</header>",
          "failureSummary": "Fix all of the following:\n  Role is not allowed for given element"
        }
      ]
    }
  ]
}
```

</details>

| Field | Description |
| ----- | ----------- |
| `url` | The scanned URL |
| `testedAt` | ISO timestamp of the scan |
| `status` | `SUCCEEDED` or `FAILED` |
| `error` | Error message (only when `status` is `FAILED`) |
| `violationsCount` | Number of failed accessibility rules |
| `passesCount` | Number of passed rules |
| `incompleteCount` | Number of rules axe-core could not decide automatically |
| `violations` | Array of violation objects with `id`, `impact`, `description`, `help`, `helpUrl`, `tags`, and failing `nodes` (`target`, `html`, `failureSummary`) |

## Use cases

- **WCAG / EAA / ADA compliance audits** — check pages against WCAG 2.2 A & AA criteria
- **CI/CD accessibility gates** — fail a build when critical violations appear
- **Scheduled monitoring** — schedule the Actor to track accessibility of your sites over time
- **Client reports** — export violation lists with help links for remediation

## Local development

```bash
# Run the Actor locally (requires Docker)
apify run
```

You can also run it directly with Python 3.13 and a local Chrome installation — Selenium Manager fetches a matching ChromeDriver automatically:

```bash
pip install apify selenium axe-selenium-python
python -m src
```

## Deployment

```bash
apify login
apify push
```

## Resources

- [axe-core rule descriptions](https://github.com/dequelabs/axe-core/blob/develop/doc/rule-descriptions.md)
- [WCAG 2.2 specification](https://www.w3.org/TR/WCAG22/)
- [Apify SDK for Python](https://docs.apify.com/sdk/python)
- [Apify Platform documentation](https://docs.apify.com/platform)
