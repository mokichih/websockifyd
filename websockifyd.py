#!/usr/bin/env python3

import os
import sys
import tomllib

PROGRAM_NAME = "websockifyd"
DEFAULT_WEBSOCKIFY_PATH = "/usr/bin/websockify"

# modes

MODE_NORMAL = 0
MODE_WRAP = 1

# Exception: OSError, tomllib.TOMLDecodeError

def load_config_file(path):
    with open(path, mode="rb") as f:
        config = tomllib.load(f)

    return config

# Exception: not thrown

def validate_config_schema(config):
    SCHEMA_CONFIG = {
            "mode": str,
            "source_addr": str,
            "source_port": str,
            "target_addr": str,
            "target_port": str,
            "wrap_command_line": list,
            "options": dict
            }

    SCHEMA_MODE = ["normal", "wrap"]

    SCHEMA_WRAP_COMMAND_LINE_ELEMENT = str

    SCHEMA_OPTIONS_VALUE = [str, bool]

    for key, value in config.items():
        if key not in SCHEMA_CONFIG:
            return (1, f"Unknown key: {key} = {value}")

        if type(value) is not SCHEMA_CONFIG[key]:
            return (1, f"Unexpected value type: {key} = {value}")

    if "mode" in config:
        if config["mode"].lower() not in SCHEMA_MODE:
            m = config["mode"]
            return (1, f"Unknown mode: mode = {m}")

    if "wrap_command_line" in config:
        for e in config["wrap_command_line"]:
            if type(e) is not SCHEMA_WRAP_COMMAND_LINE_ELEMENT:
                return (1, f"Unexpected value type: wrap_command_line = [..., {e}, ...]")

    if "options" in config:
        for key, value in config["options"].items():
            if type(value) not in SCHEMA_OPTIONS_VALUE:
                return (1, f"Unexpected value type: options.{key} = {value}")

            if type(value) is bool and value is False:
                return (1, f"Boolean value must be true: options.{key} = {value}")

    return (0, None)

# internal representation
# Invariant is as desribed in __validate_consistency(), plus type(self.options) is dict.

class IR:
    def __init__(self):
        self.reset()

    # Reset to consistent IR.
    # To call this method, IR consistency is not needed.

    def reset(self):
        self.mode = MODE_NORMAL
        self.source_addr = None
        self.source_port = ""
        self.target_addr = ""
        self.target_port = ""
        self.wrap_command_line = None
        self.options = {}

    def __set_default_values(self):
        self.mode = MODE_NORMAL
        self.source_addr = None
        self.source_port = None
        self.target_addr = None
        self.target_port = None
        self.wrap_command_line = None
        self.options = {}

    def __parse_config(self, config):
        if "mode" in config:
            if config["mode"].lower() == "normal":
                self.mode = MODE_NORMAL
            elif config["mode"].lower() == "wrap":
                self.mode = MODE_WRAP

        if "source_addr" in config:
            self.source_addr = config["source_addr"]

        if "source_port" in config:
            self.source_port = config["source_port"]

        if "target_addr" in config:
            self.target_addr = config["target_addr"]

        if "target_port" in config:
            self.target_port = config["target_port"]

        if "wrap_command_line" in config:
            self.wrap_command_line = config["wrap_command_line"].copy()

        if "options" in config:
            self.options = config["options"].copy()

    def __validate_consistency(self):
        if self.source_addr is not None and self.source_port is None:
            return (1, "source_addr must not be specified without source_port")

        if self.target_addr is None and self.target_port is not None:
            return (1, "target_port must not be specified without target_addr")

        if self.target_addr is not None and self.target_port is None:
            return (1, "target_addr must not be specified without target_port")

        if self.mode == MODE_NORMAL:
            if self.wrap_command_line is not None:
                return (1, "wrap_command_line must not be specified in normal mode")

        if self.mode == MODE_WRAP:
            if self.target_addr is not None:
                return (1, "target_addr must not be specified in wrap mode")

            if self.wrap_command_line is None:
                return (1, "wrap_command_line must be specified in wrap mode")

        return (0, None)

    # Build IR from config.
    # To call this method, IR consistency is not needed.
    # On failure, IR consistency is not guaranteed.

    def build(self, config):
        self.__set_default_values()

        self.__parse_config(config)

        return self.__validate_consistency()

# Exception: not thrown

def make_argument_list(ir):
    argv = []

    for key, value in ir.options.items():
        if len(key) == 1:
            kk = "-" + key
        else:
            kk = "--" + key

        if type(value) is str:
            argv.append(kk)
            argv.append(value)

        elif type(value) is bool:
            argv.append(kk)

    if ir.source_addr is not None and ir.source_port is not None:
        source = ir.source_addr + ":" + ir.source_port
    elif ir.source_addr is None and ir.source_port is not None:
        source = ir.source_port
    else:
        source = None

    if ir.target_addr is not None:
        target = ir.target_addr + ":" + ir.target_port
    else:
        target = None

    if ir.mode == MODE_NORMAL:
        if source is not None:
            argv.append(source)
        if target is not None:
            argv.append(target)

    elif ir.mode == MODE_WRAP:
        if source is not None:
            argv.append(source)
        argv.append("--")
        argv.extend(ir.wrap_command_line)

    return argv

# Exception: OSError

def execute_websockify(path, argv):
    os.execv(path, [path] + argv)

def main():
    if len(sys.argv) != 2:
        print(f"{PROGRAM_NAME}: Usage: {sys.argv[0]} CONFIG_FILE", file=sys.stderr)
        exit(1)

    config_file_path = sys.argv[1]

    # Not implemented
    websockify_path = DEFAULT_WEBSOCKIFY_PATH

    try:
        config = load_config_file(config_file_path)
    except OSError as e:
        print(f"{PROGRAM_NAME}: loading config file: {e}", file=sys.stderr)
        exit(1)
    except tomllib.TOMLDecodeError as e:
        print(f"{PROGRAM_NAME}: loading config file: {e}", file=sys.stderr)
        exit(1)

    (code, message) = validate_config_schema(config)
    if (code):
        print(f"{PROGRAM_NAME}: config schema validation: {message}", file=sys.stderr)
        exit(1)

    ir = IR()
    (code, message) = ir.build(config)
    if (code):
        print(f"{PROGRAM_NAME}: IR build: {message}", file=sys.stderr)
        exit(1)

    argv = make_argument_list(ir)

    try:
        execute_websockify(websockify_path, argv)
    except OSError as e:
        print(f"{PROGRAM_NAME}: executing websockify: {e}", file=sys.stderr)
        exit(1)

if __name__ == "__main__":
    main()
