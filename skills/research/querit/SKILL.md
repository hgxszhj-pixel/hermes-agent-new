---
name: querit
description: Search using Querit AI API — a powerful search service for retrieving relevant information from various sources.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [Research, Search, API, Querit, Information Retrieval]
    related_skills: [arxiv, web-search]
required_environment_variables:
  - name: QUERIT_API_KEY
    prompt: "Querit API key"
    help: "Get your API key from https://querit.ai"
    required_for: "API authentication"
    password: true
---

# Querit AI Search

Search using Querit AI API to retrieve relevant information from various sources. This skill requires a Querit API key to function.

## When to Use

- When you need to search for specific information using the Querit AI search service
- When you want aggregated search results from multiple sources
- When you explicitly want to use Querit instead of other search methods



## Quick Reference

| Action | Command |
|--------|---------|
| Basic search | `python ~/.hermes/skills/research/querit/scripts/search_querit.py "your query"` |
| Search with limit | `python ~/.hermes/skills/research/querit/scripts/search_querit.py "your query" --count 20` |
| Raw API call | `curl -s --compressed "https://api.querit.ai/v1/search" --header "Accept: application/json" --header "Authorization: Bearer $QUERIT_API_KEY" --data '{"query": "hello world", "count": 10}'` |

## Setup

This skill requires a Querit API key.

### Getting an API Key

Get your API key from https://querit.ai

### Script Location

All commands below use the full path to the script: `~/.hermes/skills/research/querit/scripts/search_querit.py`

If your skill is installed in a different location, find it with:
```bash
find ~/.hermes/skills -name "search_querit.py" 2>/dev/null
```

## Searching

### Basic search

```bash
python ~/.hermes/skills/research/querit/scripts/search_querit.py "artificial intelligence trends"
```

### Search with custom result count

```bash
python ~/.hermes/skills/research/querit/scripts/search_querit.py "machine learning" --count 20
```

### Raw curl command

```bash
curl -s --compressed "https://api.querit.ai/v1/search" \
  --header "Accept: application/json" \
  --header "Authorization: Bearer $QUERIT_API_KEY" \
  --data '{
    "query": "hello world",
    "count": 10
  }' | python3 -m json.tool
```

## API Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `query` | string | required | Search query string |
| `count` | integer | 10 | Number of results to return |

## Helper Script

The `~/.hermes/skills/research/querit/scripts/search_querit.py` script provides a convenient interface (always use the full path when calling the script):

```bash
# Basic usage
python ~/.hermes/skills/research/querit/scripts/search_querit.py "search query"

# With result count
python ~/.hermes/skills/research/querit/scripts/search_querit.py "search query" --count 15

# Pretty-printed JSON output
python ~/.hermes/skills/research/querit/scripts/search_querit.py "search query" --json
```

## Response Format

The API returns JSON. Typical response structure:

```json
{
  "took": "150ms",
  "error_code": 200,
  "error_msg": "success",
  "search_id": 12345,
  "query_context": {
    "query": "your search query"
  },
  "results": {
    "result": [
      {
        "url": "https://example.com/page",
        "page_age": "2024-01-15T08:30:00Z",
        "title": "Result Title",
        "snippet": "Description or snippet of the result...",
        "site_name": "Example Site",
        "site_icon": "https://example.com/favicon.ico"
      }
    ]
  }
}
```

### Response Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `took` | string | Required | Server-side response time |
| `error_code` | integer | Required | Error code (200 for success) |
| `error_msg` | string | Required | Error message |
| `search_id` | integer | Required | Unique request reference for support |
| `query_context` | object | Required | Information about the search query |
| `query_context.query` | string | Required | The search query that was executed |
| `results` | object | Required | Search result set |
| `results.result` | array | Required | Array of search result objects |
| `results.result[].url` | string | Optional | The URL of the search result |
| `results.result[].title` | string | Optional | The title of the search result |
| `results.result[].snippet` | string | Optional | Brief snippet from the web page |
| `results.result[].page_age` | string | Optional | Age of result in UTC+0 |
| `results.result[].site_name` | string | Optional | Website name |
| `results.result[].site_icon` | string | Optional | Favicon URL |

## Error Handling

Common errors and solutions:

| Error | Cause | Solution |
|-------|-------|----------|
| 401 Unauthorized | Invalid API key | Check `QUERIT_API_KEY` is set correctly |
| 429 Too Many Requests | Rate limit exceeded | Wait before retrying |
| Empty results | No matches found | Try different search terms |

## Verification

To verify the skill is working:

```bash
python ~/.hermes/skills/research/querit/scripts/search_querit.py "test" --count 5
```

If configured correctly, you should see search results formatted in the output.

## Notes

- **API Key Required**: This skill requires a valid Querit API key
- Results may vary based on the search query complexity
- Use `--compressed` flag with curl for faster transfers
- JSON responses can be piped through `python3 -m json.tool` for readability
- Declared environment variables are automatically passed to sandboxed environments (terminal, execute_code, Docker, Modal)
