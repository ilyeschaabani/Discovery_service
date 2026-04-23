from fastapi import FastAPI
from core.orchestrator import analyze_repo
from generators.docker_compose_generator import generate_docker_compose
from generators.exporter import export_project

app = FastAPI()


@app.post("/analyze")
def analyze(payload: dict):

    repo_url = payload["repo_url"]
    branch = payload.get("branch", "main")

    # STEP 1: analyze
    result = analyze_repo(repo_url, branch)

    services = result.get("services", [])
    ports = result.get("ports", [])
    databases = result.get("databases", [])

    # STEP 2: generate compose
    compose = generate_docker_compose(
        services,
        ports,
        databases
    )

    # STEP 3: export files
    export_info = export_project(
        output_dir="./output",
        compose=compose,
        services=services
    )

    # STEP 4: return summary only
    return {
        "status": "success",
        "output": export_info,
        "services_detected": len(services)
    }