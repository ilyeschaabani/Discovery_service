import json
import re
from github_scanner.github_api import get_file_content

def extract_service_details(service, files, repo_url, branch="main"):
    details = {
        "language_version": None,
        "dependencies": [],
        "env_vars": {}
    }
    # Node.js
    if service["type"] == "node":
        for f in files:
            if f.endswith("package.json") and service["name"].lower() in f.lower():
                content = get_file_content(repo_url, f, branch)
                try:
                    data = json.loads(content)
                    details["language_version"] = data.get("engines", {}).get("node")
                    deps = data.get("dependencies", {})
                    details["dependencies"] = list(deps.keys())
                except Exception:
                    pass
    # Spring Boot (Java)
    if service["type"] == "spring_boot":
        for f in files:
            if f.endswith("pom.xml") and service["name"].lower() in f.lower():
                content = get_file_content(repo_url, f, branch)
                match = re.search(r"<java\.version>(.*?)</java\.version>", content)
                if match:
                    details["language_version"] = match.group(1)
                details["dependencies"] = re.findall(r"<artifactId>(.*?)</artifactId>", content)

    # Symfony (PHP)
    if service["type"] == "symfony":
        for f in files:
            if f.endswith("composer.json"):
                content = get_file_content(repo_url, f, branch)
                try:
                    data = json.loads(content)
                    # Language version
                    php_version = data.get("require", {}).get("php")
                    details["language_version"] = php_version
                    # Dependencies
                    deps = data.get("require", {})
                    details["dependencies"] = [k for k in deps.keys() if k != "php"]
                except Exception:
                    pass
            if f.endswith(".env") and service["name"].lower() in f.lower():
                content = get_file_content(repo_url, f, branch)
                for line in content.splitlines():
                    if "=" in line:
                        k, v = line.split("=", 1)
                        details["env_vars"][k.strip()] = v.strip()

    # Flutter (Dart)
    if service["type"] == "flutter":
        for f in files:
            if f.endswith(".env") and service["name"].lower() in f.lower():
                content = get_file_content(repo_url, f, branch)
                for line in content.splitlines():
                    if "=" in line:
                        k, v = line.split("=", 1)
                        details["env_vars"][k.strip()] = v.strip()
            if f.endswith("pubspec.yaml") and service["name"].lower() in f.lower():
                content = get_file_content(repo_url, f, branch)
                # Extract Dart/Flutter version
                match = re.search(r"sdk:\s*'?(.*?)'?\n", content)
                if match:
                    details["language_version"] = match.group(1)
                # Extract dependencies
                deps_section = False
                for line in content.splitlines():
                    if line.strip() == "dependencies:":
                        deps_section = True
                        continue
                    if deps_section:
                        if line.strip() == "" or line.startswith(" "):
                            dep = line.strip().split(":")[0]
                            if dep:
                                details["dependencies"].append(dep)
                        else:
                            break
            if f.endswith(".env") and service["name"].lower() in f.lower():
                content = get_file_content(repo_url, f, branch)
                for line in content.splitlines():
                    if "=" in line:
                        k, v = line.split("=", 1)
                        details["env_vars"][k.strip()] = v.strip()
    # Python
    if service["type"] == "python":
        for f in files:
            if f.endswith("requirements.txt") and service["name"].lower() in f.lower():
                content = get_file_content(repo_url, f, branch)
                details["dependencies"] = [line.strip() for line in content.splitlines() if line.strip() and not line.startswith("#")]
            if f.endswith(".env") and service["name"].lower() in f.lower():
                content = get_file_content(repo_url, f, branch)
                for line in content.splitlines():
                    if "=" in line:
                        k, v = line.split("=", 1)
                        details["env_vars"][k.strip()] = v.strip()
                                     
    # Common: .env or application.properties
    for f in files:
        if (f.endswith(".env") or f.endswith("application.properties")) and service["name"].lower() in f.lower():
            content = get_file_content(repo_url, f, branch)
            for line in content.splitlines():
                if "=" in line:
                    k, v = line.split("=", 1)
                    details["env_vars"][k.strip()] = v.strip()


                    
    
                    
    return details