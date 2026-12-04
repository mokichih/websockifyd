#!/bin/python3

import os
import sys
import tomllib

PROGRAM_NAME = "websockifyd"
WEBSOCKIFY_PATH = "/bin/websockify"

# modes
MODE_NORMAL = 0
MODE_WRAP = 1

# Parses command line arguments.

if len(sys.argv) != 2:
    print(f"{PROGRAM_NAME}: Usage: {sys.argv[0]} CONFIG_FILE")
    exit(1)

config_file_path = sys.argv[1]

# Opens config file.

with open(config_file_path, mode="rb") as f:
    config = tomllib.load(f)

# Validates config file schema.

CONFIG_TYPES = {
        "mode": str,
        "source_addr": str,
        "source_port": str,
        "target_addr": str,
        "target_port": str,
        "wrap_command_line": list,
        "options": dict
        }

MODE_VALUE = ["normal", "wrap"]

WRAP_COMMAND_LINE_ELEMENT_TYPE = str

OPTIONS_TYPE = [str, bool]

for key, value in config.items():
    if key not in CONFIG_TYPES:
        print(f"{PROGRAM_NAME}: Unknown key: {key} = {value}")
        exit(1)

    if type(value) is not CONFIG_TYPES[key]:
        print(f"{PROGRAM_NAME}: Unexpected value type: {key} = {value}")
        exit(1)

if "mode" in config:
    if config["mode"].lower() not in MODE_VALUE:
        m = config["mode"]
        print(f"{PROGRAM_NAME}: Unknown mode: mode = {m}")
        exit(1)

if "wrap_command_line" in config:
    for e in config["wrap_command_line"]:
        if type(e) is not WRAP_COMMAND_LINE_ELEMENT_TYPE:
            print(f"{PROGRAM_NAME}: Unexpected value type: wrap_command_line = [..., {e}, ...]")
            exit(1)

if "options" in config:
    for key, value in config["options"].items():
        if type(value) not in OPTIONS_TYPE:
            print(f"{PROGRAM_NAME}: Unexpected value type: options.{key} = {value}")
            exit(1)

        if type(value) is bool and value is False:
            print(f"{PROGRAM_NAME}: Boolean value must be true: options.{key} = {value}")
            exit(1)

# Sets default values for positional arguments.

mode = MODE_NORMAL
source_addr = None
source_port = None
target_addr = None
target_port = None
wrap_command_line = None

# Parses positional arguments from config file.

if "mode" in config:
    if config["mode"].lower() == "normal":
        mode = MODE_NORMAL
    elif config["mode"].lower() == "wrap":
        mode = MODE_WRAP

if "source_addr" in config:
    source_addr = config["source_addr"]

if "source_port" in config:
    source_port = config["source_port"]

if "target_addr" in config:
    target_addr = config["target_addr"]

if "target_port" in config:
    target_port = config["target_port"]

if "wrap_command_line" in config:
    wrap_command_line = config["wrap_command_line"]

# Checks if positional arguments are consistent.

if source_addr is not None and source_port is None:
    print(f"{PROGRAM_NAME}: source_addr must not be specified without source_port")
    exit(1)

if target_addr is None and target_port is not None:
    print(f"{PROGRAM_NAME}: target_port must not be specified without target_addr")
    exit(1)

if target_addr is not None and target_port is None:
    print(f"{PROGRAM_NAME}: target_addr must not be specified without target_port")
    exit(1)

if mode == MODE_NORMAL:
    if wrap_command_line is not None:
        print(f"{PROGRAM_NAME}: wrap_command_line must not be specified in normal mode")
        exit(1)

if mode == MODE_WRAP:
    if target_addr is not None:
        print(f"{PROGRAM_NAME}: target_addr must not be specified in wrap mode")
        exit(1)

    if wrap_command_line is None:
        print(f"{PROGRAM_NAME}: wrap_command_line must be specified in wrap mode")
        exit(1)

# Makes an arugment list which is passed to websockify.

argv = []

if "options" in config:
    for key, value in config["options"].items():
        if len(key) == 1:
            kk = "-" + key
        else:
            kk = "--" + key

        if type(value) is str:
            argv.append(kk)
            argv.append(value)

        elif type(value) is bool:
            argv.append(kk)

if source_addr is not None and source_port is not None:
    source = source_addr + ":" + source_port
elif source_addr is None and source_port is not None:
    source = source_port
else:
    source = None

if target_addr is not None:
    target = target_addr + ":" + target_port
else:
    target = None

if mode == MODE_NORMAL:
    if source is not None:
        argv.append(source)
    if target is not None:
        argv.append(target)

elif mode == MODE_WRAP:
    if source is not None:
        argv.append(source)
    argv.append("--")
    argv.extend(wrap_command_line)

# Executes websockify with the arguments.

os.execv(WEBSOCKIFY_PATH, [WEBSOCKIFY_PATH] + argv)
