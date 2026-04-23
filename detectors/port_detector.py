import re

from github_scanner.github_api import get_file_content


PORT_PATTERNS = [

    # Spring
    r"server\.port\s*=\s*(\d+)",

    # env
    r"SERVER_PORT\s*=\s*(\d+)",

    # Quarkus
    r"quarkus\.http\.port\s*=\s*(\d+)",

    # Flask/FastAPI
    r"PORT\s*=\s*(\d+)",

    # Django
    r"runserver\s+(\d+)",

    # Node scripts
    r"--port\s+(\d+)",
    r"-p\s+(\d+)"
]


# =========================
# Explicit parsing
# =========================

def extract_port(content):

    if not content:
        return None

    for pattern in PORT_PATTERNS:

        m = re.search(pattern, content)

        if m:
            return int(m.group(1))

    return None


# =========================
# Default framework ports
# =========================

def get_default_port(service):

    typ = service.get("type", "").lower()
    name = service["name"].lower()

    # Framework defaults

    if typ == "spring_boot":
        return 8080

    if typ in ["react", "next", "node"]:
        return 3000

    if typ == "angular":
        return 4200

    if typ == "symfony":
        return 8000

    # Microservice heuristics

    if "gateway" in name:
        return 8080

    if "eureka" in name:
        return 8761

    if "auth" in name:
        return 8081

    return "unknown"


# =========================
# Detect ports
# =========================

def detect_ports(repo_url, files, services, branch="main"):

    results = []

    for svc in services:

        service_name = svc["name"]

        detected_port = None

        # -------------------------
        # 1. explicit config files
        # -------------------------

        for f in files:

            if service_name not in f:
                continue

            if (
                "application.properties" in f
                or "application.yml" in f
                or "application.yaml" in f
                or f.endswith(".env")
                or f.endswith("package.json")
            ):

                content = get_file_content(
                    repo_url,
                    f,
                    branch
                )

                port = extract_port(content)

                if port:
                    detected_port = port
                    break

        # -------------------------
        # 2. fallback defaults
        # -------------------------

        if not detected_port:
            detected_port = get_default_port(svc)

        results.append({
            "service": service_name,
            "port": detected_port
        })

    return results