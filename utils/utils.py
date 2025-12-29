import os
import yaml
import logging
import shutil
import sys

def load_config(config_path="config.yaml"):
    if not os.path.exists(config_path):
        raise FileNotFoundError(f"Config file not found: {config_path}")
    with open(config_path, "r") as f:
        return yaml.safe_load(f)

def setup_logging(log_file):
    logger = logging.getLogger(log_file)

    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    fh = logging.FileHandler(log_file)
    fh.setFormatter(formatter)

    ch = logging.StreamHandler(sys.stdout)
    ch.setFormatter(formatter)

    logger.addHandler(fh)
    logger.addHandler(ch)

    return logger

def check_tool(tool_name, config=None):
    if config and "tools" in config and tool_name in config["tools"]:
        tool_path = config["tools"][tool_name]
        if os.path.exists(tool_path) or shutil.which(tool_path):
            return tool_path
        raise FileNotFoundError(f"Tool not found: {tool_path}")

    tool_path = shutil.which(tool_name)
    if tool_path:
        return tool_path

    raise FileNotFoundError(f"Required tool '{tool_name}' not found in PATH")
