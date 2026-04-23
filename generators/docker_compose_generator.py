from collections import defaultdict


# =========================
# DB IMAGE MAPPING
# =========================
DB_IMAGES = {
    "mongodb": "mongo:6",
    "mysql": "mysql:8",
    "postgresql": "postgres:15",
    "redis": "redis:7"
}


# =========================
# GENERATE DB SERVICE
# =========================
def generate_db_service(db_type):

    if db_type == "mongodb":
        return {
            "image": DB_IMAGES["mongodb"],
            "container_name": "mongodb",
            "ports": ["27017:27017"]
        }

    if db_type == "mysql":
        return {
            "image": DB_IMAGES["mysql"],
            "container_name": "mysql",
            "environment": {
                "MYSQL_ROOT_PASSWORD": "root",
                "MYSQL_DATABASE": "app"
            },
            "ports": ["3306:3306"]
        }

    if db_type == "postgresql":
        return {
            "image": DB_IMAGES["postgresql"],
            "container_name": "postgres",
            "environment": {
                "POSTGRES_USER": "postgres",
                "POSTGRES_PASSWORD": "postgres",
                "POSTGRES_DB": "app"
            },
            "ports": ["5432:5432"]
        }

    if db_type == "redis":
        return {
            "image": DB_IMAGES["redis"],
            "container_name": "redis",
            "ports": ["6379:6379"]
        }

    return None


# =========================
# MAIN GENERATOR
# =========================
def generate_docker_compose(services, ports, databases):

    compose = {
        "version": "3.8",
        "services": {}
    }

    port_map = {p["service"]: p["port"] for p in ports}
    db_map = {d["service"]: d["database"] for d in databases}

    used_dbs = set()

    # =========================
    # CREATE APP SERVICES
    # =========================
    for svc in services:

        name = svc["name"]
        lower_name = name.lower()

        service_block = {
            "build": f"./{name}",
            "container_name": name.lower(),
            "ports": [],
            "networks": ["app-network"]
        }

        # PORT
        port = port_map.get(name)
        if port:
            service_block["ports"].append(f"{port}:{port}")

        # DB DEPENDENCY
        db = db_map.get(name)

        if db and db not in ["none", "unknown"]:
            service_block["depends_on"] = [db]
            used_dbs.add(db)

        # SPECIAL CASES
        if "gateway" in lower_name or "eureka" in lower_name:
            service_block.pop("depends_on", None)

        compose["services"][name.lower()] = service_block

    # =========================
    # CREATE DB SERVICES
    # =========================
    for db in used_dbs:

        db_service = generate_db_service(db)

        if db_service:
            compose["services"][db] = db_service

    # =========================
    # NETWORK
    # =========================
    compose["networks"] = {
        "app-network": {
            "driver": "bridge"
        }
    }

    return compose