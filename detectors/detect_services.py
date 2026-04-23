from collections import defaultdict

ENTRY_FILES = {
    "pom.xml": "spring_boot",
    "package.json": "node",
    "composer.json": "php",
    "pubspec.yaml": "flutter"
}

IGNORE = {
    "node_modules", "vendor", ".git",
    "dist", "build", "target",
    "__pycache__", ".idea", ".vscode",
    "public/assets/vendor",
    "src", "main", "java", "resources",
    "classes", "kotlin"
}

ROOT_IGNORE = {
    "backend", "frontend", "app", "apps", "api", "services"
}


def detect_frontend_type(file: str):
    f = file.lower()

    if "angular.json" in f:
        return "angular"
    if "next.config" in f:
        return "next"
    if "vue.config" in f:
        return "vue"
    if "react" in f or "jsx" in f:
        return "react"

    return "node"


def extract_service(parts):

    if not parts:
        return None

    for i in range(len(parts) - 1, -1, -1):

        p = parts[i]

        if not p:
            continue

        if p in IGNORE:
            continue

        if p.lower() in ROOT_IGNORE:
            continue

        if p.startswith("."):
            continue

        return p

    return None


def detect_services(files, project_type=None):

    if project_type == "flutter":
        return [{"name": "app", "type": "flutter", "score": 100}]

    if project_type == "symfony":
        return [{"name": "app", "type": "symfony", "score": 100}]

    services = defaultdict(int)
    types = {}
    has_node_project = False

    for f in files:

        lower_file = f.lower()

        # 🚫 ignore compiled/build folders
        if "target/" in lower_file or "build/" in lower_file:
            continue

        parts = [p for p in f.split("/") if p]
        if len(parts) <= 1:
            continue

        filename = parts[-1]

        if filename == "package.json":
            has_node_project = True

        # ENTRY FILES
        if filename in ENTRY_FILES:

            service = extract_service(parts[:-1])

            if service:
                services[service] += 10
                types[service] = ENTRY_FILES[filename]

                if filename == "package.json":
                    types[service] = detect_frontend_type(f)

        # SPRING SIGNAL
        if filename in ["application.properties", "application.yml", "application.yaml"]:

            service = extract_service(parts[:-1])

            if service:
                services[service] += 3
                types[service] = "spring_boot"

        # DOCKER SIGNAL
        if "dockerfile" in lower_file:

            service = extract_service(parts[:-1])

            if service:
                services[service] += 2

        # 🚫 DO NOT treat docker-compose as service
        if "docker-compose" in lower_file:
            continue

    # FALLBACK
    if not services and has_node_project:
        return [{
            "name": "frontend",
            "type": "node",
            "score": 5
        }]

    result = []

    for name, score in services.items():

        if score < 4:
            continue

        result.append({
            "name": name,
            "type": types.get(name, "unknown"),
            "score": score
        })

    return sorted(result, key=lambda x: x["score"], reverse=True)