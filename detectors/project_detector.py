def detect_project_type(files):

    score = {
        "microservices": 0,
        "spring-monolith": 0,
        "symfony": 0,
        "node": 0,
        "flutter": 0,
        "python": 0,
        "go": 0,
        "rust": 0
    }

    # -------------------
    # JAVA / SPRING
    # -------------------
    pom_count = sum(1 for f in files if f.endswith("pom.xml"))

    if pom_count > 1:
        score["microservices"] += 5
    elif pom_count == 1:
        score["spring-monolith"] += 5

    if any("eureka" in f.lower() for f in files):
        score["microservices"] += 3

    if any("gateway" in f.lower() for f in files):
        score["microservices"] += 3

    # -------------------
    # SYMFONY
    # -------------------
    if any(f.endswith("composer.json") for f in files):
        score["symfony"] += 5

    # -------------------
    # NODE / FRONTEND
    # -------------------
    if any(f.endswith("package.json") for f in files):
        score["node"] += 3

    if any("next.config" in f for f in files):
        score["node"] += 2

    # -------------------
    # FLUTTER
    # -------------------
    if any(f.endswith("pubspec.yaml") for f in files):
        score["flutter"] += 5

    # -------------------
    # PYTHON
    # -------------------
    if any(f.endswith("requirements.txt") for f in files):
        score["python"] += 3

    # -------------------
    # GO
    # -------------------
    if any(f.endswith("go.mod") for f in files):
        score["go"] += 3

    # -------------------
    # RUST
    # -------------------
    if any(f.endswith("Cargo.toml") for f in files):
        score["rust"] += 3

    best = max(score, key=score.get)

    return best if score[best] > 0 else "unknown"