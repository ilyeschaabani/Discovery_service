import requests
import os
import base64

GITHUB_API = "https://api.github.com"

GITHUB_TOKEN = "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"

HEADERS = {}

if GITHUB_TOKEN:
    HEADERS["Authorization"] = f"Bearer {GITHUB_TOKEN}"


# =========================
# Parse repo URL
# =========================

def parse_repo_url(repo_url):

    repo_url = repo_url.replace(".git", "").rstrip("/")

    parts = repo_url.split("/")

    if len(parts) < 2:
        raise Exception("Invalid repository URL")

    return parts[-2], parts[-1]


# =========================
# Default branch
# =========================

def get_default_branch(repo_url):

    owner, repo = parse_repo_url(repo_url)

    url = f"{GITHUB_API}/repos/{owner}/{repo}"

    r = requests.get(url, headers=HEADERS)

    if r.status_code != 200:
        raise Exception(r.text)

    return r.json()["default_branch"]


# =========================
# FIX: Get commit SHA
# =========================

def get_branch_sha(repo_url, branch):

    owner, repo = parse_repo_url(repo_url)

    url = f"{GITHUB_API}/repos/{owner}/{repo}/branches/{branch}"

    r = requests.get(url, headers=HEADERS)

    if r.status_code != 200:
        raise Exception(r.text)

    return r.json()["commit"]["sha"]


# =========================
# FIXED repo tree
# =========================

def get_repo_tree(repo_url, branch=None):

    owner, repo = parse_repo_url(repo_url)

    if not branch:
        branch = get_default_branch(repo_url)

    # IMPORTANT FIX
    sha = get_branch_sha(repo_url, branch)

    url = (
        f"{GITHUB_API}/repos/"
        f"{owner}/{repo}"
        f"/git/trees/{sha}?recursive=1"
    )

    r = requests.get(
        url,
        headers=HEADERS
    )

    if r.status_code != 200:
        raise Exception(r.text)

    data = r.json()

    files = []

    for item in data["tree"]:

        if item["type"] == "blob":
            files.append(item["path"])

    return files


# =========================
# Read file content
# =========================

def get_file_content(repo_url, file_path, branch=None):

    owner, repo = parse_repo_url(repo_url)

    if not branch:
        branch = get_default_branch(repo_url)

    url = (
        f"{GITHUB_API}/repos/"
        f"{owner}/{repo}/contents/{file_path}"
        f"?ref={branch}"
    )

    r = requests.get(
        url,
        headers=HEADERS
    )

    if r.status_code != 200:
        return None

    data = r.json()

    if "content" not in data:
        return None

    content = base64.b64decode(
        data["content"]
    ).decode(
        "utf-8",
        errors="ignore"
    )

    return content


# =========================
# Config files
# =========================

def get_config_files(files):

    targets = []

    for f in files:

        if (
            f.endswith("application.properties")
            or f.endswith("application.yml")
            or f.endswith("application.yaml")
            or "docker-compose" in f.lower()
        ):
            targets.append(f)

    return targets


# =========================
# Important files
# =========================

def detect_important_files(files):

    excluded_dirs = [
        "node_modules/",
        "vendor/",
        ".git/",
        "dist/",
        "build/",
        "target/",
        ".next/",
        "__pycache__/",
        ".idea/",
        ".vscode/"
    ]

    important_patterns = [
        "pom.xml",
        "package.json",
        "composer.json",
        "pubspec.yaml",
        "Dockerfile",
        "docker-compose.yml",
        "docker-compose.yaml",
        "requirements.txt",
        "pyproject.toml",
        "go.mod",
        "Cargo.toml",
        ".env",
        "application.properties",
        "application.yml",
        "application.yaml"
    ]

    detected = []

    for f in files:

        if any(f.startswith(x) for x in excluded_dirs):
            continue

        for p in important_patterns:

            if f.endswith(p):
                detected.append(f)
                break

    return detected