import os
from utils.file_writer import write_yaml_file, write_text_file
from generators.dockerfile_generator import generate_dockerfile


def export_project(output_dir, compose, services):

    # =========================
    # 1. docker-compose.yml
    # =========================
    compose_path = os.path.join(output_dir, "docker-compose.yml")
    write_yaml_file(compose_path, compose)

    # =========================
    # 2. Dockerfiles
    # =========================
    for svc in services:

        name = svc["name"]
        dockerfile_content = generate_dockerfile(svc)

        dockerfile_path = os.path.join(
            output_dir,
            name,
            "Dockerfile"
        )

        write_text_file(dockerfile_path, dockerfile_content)

    return {
        "output_path": output_dir,
        "files_generated": len(services) + 1
    }