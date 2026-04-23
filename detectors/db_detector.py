import re
from collections import defaultdict
from github_scanner.github_api import get_file_content

# =========================
# DB PATTERNS
# =========================
DB_PATTERNS = {
    "postgresql": [
        r"postgresql://",
        r"jdbc:postgresql",
        r"spring\.datasource\.url=.*postgres"
    ],
    "mysql": [
        r"mysql://",
        r"jdbc:mysql",
        r"spring\.datasource\.url=.*mysql"
    ],
    "mongodb": [
        r"mongodb://",
        r"spring\.data\.mongodb"
    ],
    "redis": [
        r"redis://",
        r"spring\.redis"
    ],
    "sqlite": [
        r"sqlite",
        r"\.db",
        r"\.sqlite"
    ],
    "oracle": [
        r"oracle",
        r"jdbc:oracle"
    ]
}

# =========================
# STRICT CONFIG FILES ONLY
# =========================
CONFIG_FILES = [
    "application.properties",
    "application.yml",
    "application.yaml",
    ".env"
]

# =========================
# EXTRACT DB FROM CONTENT
# =========================
def extract_db(content):

    if not content:
        return None

    content = content.lower()

    for db, patterns in DB_PATTERNS.items():
        for p in patterns:
            if re.search(p, content):
                return db

    return None


# =========================
# SERVICE DB DETECTION (FIXED)
# =========================
def detect_db_for_service(repo_url, files, service_name, branch="main"):

    db_votes = defaultdict(int)

    # =========================
    # 1. LOCAL SERVICE SCAN
    # =========================
    for f in files:

        f_lower = f.lower()

        if not any(x in f_lower for x in CONFIG_FILES):
            continue

        if service_name.lower() not in f_lower:
            continue

        content = get_file_content(repo_url, f, branch)
        db = extract_db(content)

        if db:
            db_votes[db] += 2  # strong weight

    # =========================
    # 2. GLOBAL FALLBACK (VERY IMPORTANT)
    # =========================
    if not db_votes:

        for f in files:

            f_lower = f.lower()

            if not any(x in f_lower for x in CONFIG_FILES):
                continue

            content = get_file_content(repo_url, f, branch)
            db = extract_db(content)

            if db:
                db_votes[db] += 1  # weaker weight

    if not db_votes:
        return "unknown"

    return max(db_votes, key=db_votes.get)


# =========================
# MAIN
# =========================
def detect_databases(repo_url, files, services, branch="main"):

    results = []

    for svc in services:

        name = svc["name"].lower()

        # 🚨 HARD RULES (ARCHITECTURE AWARE)
        if "gateway" in name or "eureka" in name:
            results.append({
                "service": svc["name"],
                "database": "none"
            })
            continue

        db = detect_db_for_service(
            repo_url,
            files,
            svc["name"],
            branch
        )

        results.append({
            "service": svc["name"],
            "database": db
        })

    return results