import urllib.request
import json

OWNER = "xxtwistedkid810"
REPO = "123asd"
BRANCH = "main"

def check_repository():
    url = (
        f"https://api.github.com/repos/{OWNER}/"
        f"{REPO}/git/trees/{BRANCH}?recursive=1"
    )

    try:
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "Python"}
        )

        with urllib.request.urlopen(req, timeout=15) as response:
            data = json.loads(response.read())

        return [
            file["path"]
            for file in data.get("tree", [])
            if file["type"] == "blob"
            and file["path"].endswith(".py")
            and file["path"].split("/")[-1] != "Main.py"
        ]

    except Exception:
        return []

if __name__ == "__main__":
    files = check_repository()
