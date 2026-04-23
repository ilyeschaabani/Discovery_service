from collections import defaultdict

# =========================
# RULE ENGINE V1 (FINAL FIX)
# =========================

def detect_rules(services, ports, databases, project_type=None):

    issues = []
    warnings = []
    recommendations = []

    port_map = {}
    db_map = defaultdict(list)

    # =========================
    # INDEX DATA
    # =========================
    for p in ports:
        port_map[p["service"]] = p.get("port")

    for d in databases:
        db_map[d["service"]].append(d.get("database"))

    # =========================
    # RULE 1 - GATEWAY RULE (FIXED)
    # =========================
    for s in services:

        name = s["name"]

        if "gateway" in name.lower():

            # ---------- PORT RULE ----------
            port = port_map.get(name)

            if port not in [None, "unknown"]:
                warnings.append({
                    "service": name,
                    "issue": "Gateway should not expose external ports unnecessarily",
                    "severity": "low"
                })

            # ---------- DB RULE (FIXED CORE BUG) ----------
            dbs = db_map.get(name, [])

            real_dbs = [
                d for d in dbs
                if d not in ["none", "unknown", None]
            ]

            if real_dbs:
                issues.append({
                    "service": name,
                    "issue": "Gateway must not have a database",
                    "severity": "high"
                })

    # =========================
    # RULE 2 - PORT CONFLICT
    # =========================
    reverse_ports = defaultdict(list)

    for service, port in port_map.items():

        if port and port != "unknown":
            reverse_ports[port].append(service)

    for port, svcs in reverse_ports.items():

        if len(svcs) > 1:
            issues.append({
                "issue": f"Port conflict on {port}",
                "services": svcs,
                "severity": "critical"
            })

    # =========================
    # RULE 3 - EUREKA STANDARD
    # =========================
    for s in services:

        name = s["name"]

        if "eureka" in name.lower():

            port = port_map.get(name)

            if port and port != 8761:
                warnings.append({
                    "service": name,
                    "issue": "Eureka should run on port 8761",
                    "current_port": port,
                    "suggested_port": 8761,
                    "severity": "medium"
                })

    # =========================
    # RULE 4 - DB CONSISTENCY
    # =========================
    db_usage = defaultdict(int)

    for dbs in db_map.values():

        for db in dbs:

            if db not in ["unknown", "none", None]:
                db_usage[db] += 1

    for db, count in db_usage.items():

        if count > 3:
            recommendations.append({
                "issue": "Shared DB detected",
                "database": db,
                "services_affected": count,
                "suggestion": "Consider database per service (microservices best practice)"
            })

    # =========================
    # RULE 5 - MISSING PORTS
    # =========================
    for s in services:

        name = s["name"]

        if name not in port_map or port_map.get(name) in [None, "unknown"]:
            warnings.append({
                "service": name,
                "issue": "Missing or unknown port configuration",
                "severity": "medium"
            })

    # =========================
    # ARCHITECTURE SCORE
    # =========================
    score = 100
    score -= len(issues) * 10
    score -= len(warnings) * 3

    score = max(0, min(100, score))

    # =========================
    # RESULT
    # =========================
    return {
        "issues": issues,
        "warnings": warnings,
        "recommendations": recommendations,
        "architecture_score": score
    }