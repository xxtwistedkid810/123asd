
import argparse
import json
import sys
import urllib.error
import urllib.parse
import urllib.request

API_URL = (
    "https://api.github.com/repos/{owner}/{repo}/git/trees/{branch}?recursive=1"
)


class TreeError(Exception):
    pass


def fetch_tree(owner: str, repo: str, branch: str) -> list[dict]:
    url = API_URL.format(
        owner=urllib.parse.quote(owner, safe=""),
        repo=urllib.parse.quote(repo, safe=""),
        branch=urllib.parse.quote(branch, safe=""),
    )
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "rr-py-scan",
            "Accept": "application/vnd.github+json",
        },
    )

    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raise TreeError(f"HTTP {exc.code} {exc.reason}") from exc
    except urllib.error.URLError as exc:
        raise TreeError(str(exc.reason)) from exc

    if payload.get("truncated"):
        raise TreeError("GitHub returned a truncated tree")
    tree = payload.get("tree")
    if not isinstance(tree, list):
        raise TreeError("GitHub response has no tree list")
    return tree


def python_files(tree: list[dict]) -> list[str]:
    found = []
    for node in tree:
        if node.get("type") != "blob":
            continue
        path = node.get("path", "")
        if not isinstance(path, str) or not path.lower().endswith(".py"):
            continue
        if path.replace("\\", "/").rsplit("/", 1)[-1].casefold() == "main.py":
            continue
        found.append(path)
    return sorted(found, key=lambda item: (item.casefold(), item))


def raw_url(owner: str, repo: str, branch: str, path: str) -> str:
    return (
        "https://raw.githubusercontent.com/"
        f"{urllib.parse.quote(owner, safe='')}/"
        f"{urllib.parse.quote(repo, safe='')}/"
        f"{urllib.parse.quote(branch, safe='')}/"
        f"{urllib.parse.quote(path, safe='/')}"
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="List .py files in a GitHub repo, excluding Main.py."
    )
    parser.add_argument("--owner", default="xxtwistedkid810")
    parser.add_argument("--repo", default="123asd")
    parser.add_argument("--branch", default="main")
    parser.add_argument("--urls", action="store_true", help="print raw file URLs")
    args = parser.parse_args()

    try:
        tree = fetch_tree(args.owner, args.repo, args.branch)
    except TreeError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    files = python_files(tree)
    if not files:
        print("no python files found, Main.py excluded")
        return 0

    for path in files:
        print(raw_url(args.owner, args.repo, args.branch, path) if args.urls else path)
    print(f"\n{len(files)} file(s) found, Main.py excluded")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
