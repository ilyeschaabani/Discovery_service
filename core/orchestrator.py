from detectors.service_details import extract_service_details
from github_scanner.github_api import get_repo_tree
from detectors.project_detector import detect_project_type
from detectors.detect_services import detect_services
from detectors.port_detector import detect_ports
from detectors.db_detector import detect_databases
from detectors.rule_engine import detect_rules

from llm.analysis_validator import validate_analysis_with_llm


def analyze_repo(repo_url, branch="main", use_llm=False):

    files = get_repo_tree(repo_url, branch)

    project_type = detect_project_type(files)
    services = detect_services(files, project_type)
    ports = detect_ports(repo_url, files, services, branch)
    databases = detect_databases(repo_url, files, services, branch)
    rules = detect_rules(services, ports, databases, project_type)

    for service in services:
        details = extract_service_details(service, files, repo_url, branch)
        service.update(details)

    result = {
        "files_count": len(files),
        "project_type": project_type,
        "services": services,
        "ports": ports,
        "databases": databases,
        "rules": rules
    }

    # =========================
    # LLM VALIDATION
    # =========================
    if use_llm:
        try:
            llm_feedback = validate_analysis_with_llm(result)
            result["llm_validation"] = llm_feedback
        except Exception as e:
            result["llm_validation"] = {"error": str(e)}

    return result