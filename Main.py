python
import urllib.request
import json
import logging

OWNER = "xxtwistedkid810"
REPO = "123asd"
BRANCH = "main"

logging.basicConfig(
    filename="github_check.log",
    level=logging.INFO,
    format="%(asctime)s - %(message)s"
)

def check_repository():
    url = (
        f"https://api.github.com/repos/{OWNER}/"
        f"{REPO}/git/trees/{BRANCH}?recursive=1"
    )

    try:
        request = urllib.request.Request(
            url,
            headers={"User-Agent": "Python-Repo-Checker"}
        )

        with urllib.request.urlopen(request, timeout=15) as response:
            data = json.loads(response.read().decode())

        files = [
            item["path"]
            for item in data.get("tree", [])
            if item["type"] == "blob"
            and item["path"].lower().endswith(".py")
            and item["path"].split("/")[-1].lower() != "main.py"
        ]

        if files:
            logging.info("Additional Python files found: %s", files)
        else:
            logging.info("No additional Python files found.")

    except Exception as error:
        logging.error("Repository check failed: %s", error)


if __name__ == "__main__":
    check_repository()
