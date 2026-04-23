import os
import yaml


def ensure_dir(path):
    os.makedirs(path, exist_ok=True)


def write_yaml_file(path, data):
    ensure_dir(os.path.dirname(path))

    with open(path, "w") as f:
        yaml.dump(data, f, sort_keys=False)


def write_text_file(path, content):
    ensure_dir(os.path.dirname(path))

    with open(path, "w") as f:
        f.write(content)