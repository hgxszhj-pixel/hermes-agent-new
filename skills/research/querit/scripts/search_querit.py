#!/usr/bin/env python3
"""Search using Querit AI API.

Usage:
    python ~/.hermes/skills/research/querit/scripts/search_querit.py "your search query"
    python ~/.hermes/skills/research/querit/scripts/search_querit.py "your search query" --count 20
    python ~/.hermes/skills/research/querit/scripts/search_querit.py "your search query" --json

Environment:
    QUERIT_API_KEY - Required. Your Querit API key.

Note:
    If QUERIT_API_KEY is not set, you will be prompted to enter it when using
    this skill in hermes chat. Alternatively, configure it manually in ~/.hermes/.env
"""
import json
import os
import sys
import urllib.request
import urllib.error
from pathlib import Path

API_URL = "https://api.querit.ai/v1/search"


def _load_hermes_env():
    """Load environment variables from ~/.hermes/.env if present."""
    hermes_home = Path(os.environ.get("HERMES_HOME", Path.home() / ".hermes"))
    env_file = hermes_home / ".env"
    if env_file.exists():
        try:
            with open(env_file, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith("#") or "=" not in line:
                        continue
                    key, _, value = line.partition("=")
                    key = key.strip()
                    value = value.strip()
                    # Remove surrounding quotes if present
                    if value.startswith('"') and value.endswith('"') and len(value) >= 2:
                        value = value[1:-1].replace('\\"', '"').replace('\\\\', '\\')
                    # Only set if not already in environment
                    if key and key not in os.environ:
                        os.environ[key] = value
        except Exception:
            pass  # Fail silently if .env can't be read


# Load .env file before checking for API key
_load_hermes_env()


def search(query: str, count: int = 10, raw_json: bool = False):
    """Search using Querit AI API."""
    api_key = os.environ.get("QUERIT_API_KEY")
    if not api_key:
        print("=" * 60, file=sys.stderr)
        print("QUERIT_API_KEY NOT CONFIGURED", file=sys.stderr)
        print("=" * 60, file=sys.stderr)
        print(file=sys.stderr)
        print("This skill requires a Querit API key to function.", file=sys.stderr)
        print(file=sys.stderr)
        print("Configuration options:", file=sys.stderr)
        print("  1. Interactive: Use 'hermes chat --skills querit' and you will be", file=sys.stderr)
        print("     prompted to enter the API key", file=sys.stderr)
        print("  2. Manual: Add the following to ~/.hermes/.env", file=sys.stderr)
        print(file=sys.stderr)
        print("        QUERIT_API_KEY=your_api_key_here", file=sys.stderr)
        print(file=sys.stderr)
        print("Get your API key from: https://querit.ai", file=sys.stderr)
        print("=" * 60, file=sys.stderr)
        sys.exit(1)

    data = json.dumps({
        "query": query,
        "count": count
    }).encode('utf-8')

    req = urllib.request.Request(
        API_URL,
        data=data,
        headers={
            "Accept": "application/json",
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "Accept-Encoding": "gzip, deflate",
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            result = response.read()
            # Handle potential gzip compression
            if response.headers.get('Content-Encoding') == 'gzip':
                import gzip
                result = gzip.decompress(result)
            data = json.loads(result.decode('utf-8'))
    except urllib.error.HTTPError as e:
        print(f"HTTP Error {e.code}: {e.reason}", file=sys.stderr)
        try:
            body = e.read().decode('utf-8')
            print(f"Response: {body}", file=sys.stderr)
        except:
            pass
        sys.exit(1)
    except urllib.error.URLError as e:
        print(f"Network error: {e.reason}", file=sys.stderr)
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"Failed to parse response: {e}", file=sys.stderr)
        sys.exit(1)

    if raw_json:
        print(json.dumps(data, indent=2, ensure_ascii=False))
    else:
        print_results(data)


def print_results(data: dict):
    """Print search results in a readable format."""
    if not isinstance(data, dict):
        print("Unexpected response format:", data)
        return

    # Handle error response
    error_code = data.get("error_code", 200)
    if error_code != 200:
        print(f"Error {error_code}: {data.get('error_msg', 'Unknown error')}")
        return

    # Extract results from nested structure: results.result[]
    results_data = data.get("results", {})
    results = results_data.get("result", []) if isinstance(results_data, dict) else []

    # Get query from query_context
    query_context = data.get("query_context", {})
    query = query_context.get("query", "Unknown query") if isinstance(query_context, dict) else "Unknown query"

    took = data.get("took", "unknown")
    search_id = data.get("search_id")

    if not results:
        print(f"No results found for: {query}")
        return

    print(f"Results for: {query}")
    if took:
        print(f"Time: {took}")
    print(f"Found {len(results)} result(s)\n")

    for i, result in enumerate(results, 1):
        if isinstance(result, dict):
            title = result.get("title", "No title")
            url = result.get("url", "")
            snippet = result.get("snippet", "")
            site_name = result.get("site_name", "")
            page_age = result.get("page_age", "")
            site_icon = result.get("site_icon", "")
        else:
            title = str(result)
            url = ""
            snippet = ""
            site_name = ""
            page_age = ""
            site_icon = ""

        print(f"{i}. {title}")
        if site_name:
            print(f"   Site: {site_name}")
        if url:
            print(f"   URL: {url}")
        if page_age:
            print(f"   Age: {page_age}")
        if snippet:
            # Truncate long snippets
            if len(snippet) > 300:
                snippet = snippet[:300] + "..."
            print(f"   {snippet}")
        if site_icon:
            print(f"   Icon: {site_icon}")
        print()

    if search_id:
        print(f"Search ID: {search_id} (provide to support if needed)")


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help"):
        print(__doc__)
        sys.exit(0)

    query_parts = []
    count = 10
    raw_json = False

    i = 0
    while i < len(args):
        if args[i] == "--count" and i + 1 < len(args):
            count = int(args[i + 1])
            i += 2
        elif args[i] == "--json":
            raw_json = True
            i += 1
        elif args[i] in ("-h", "--help"):
            print(__doc__)
            sys.exit(0)
        else:
            query_parts.append(args[i])
            i += 1

    if not query_parts:
        print("Error: No search query provided.", file=sys.stderr)
        print("Usage: python ~/.hermes/skills/research/querit/scripts/search_querit.py 'your query'", file=sys.stderr)
        sys.exit(1)

    query = " ".join(query_parts)
    search(query=query, count=count, raw_json=raw_json)
