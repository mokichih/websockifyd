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
    print(f"{PROGRAM_NAME}: Usage: {sys.argv[0]} config")
    exit(1)

config_file_path = sys.argv[1]

# Parses positional arguments from config file.

mode = None
source_addr = None
source_port = None
target_addr = None
target_port = None
wrap_command_line = None

with open(config_file_path, mode="rb") as f:
    config = tomllib.load(f)

if "mode" in config:
    if type(config["mode"]) is not str:
        print("{}: Value type must be string: mode = {}".format(PROGRAM_NAME, config["mode"]))
        exit(1)

    if config["mode"].lower() == "normal":
        mode = MODE_NORMAL
    elif config["mode"].lower() == "wrap":
        mode = MODE_WRAP
    else:
        print("{}: Unknown mode: {}".format(PROGRAM_NAME, config["mode"]))
        exit(1)

if "source_addr" in config:
    if (type(config["source_addr"]) is not str):
        print("{}: Value type must be string: source_addr = {}".format(PROGRAM_NAME, config["source_addr"]))
        exit(1)
    source_addr = config["source_addr"]

if "source_port" in config:
    if (type(config["source_port"]) is not str):
        print("{}: Value type must be string: source_port = {}".format(PROGRAM_NAME, config["source_port"]))
        exit(1)
    source_port = config["source_port"]

if "target_addr" in config:
    if (type(config["target_addr"]) is not str):
        print("{}: Value type must be string: target_addr = {}".format(PROGRAM_NAME, config["target_addr"]))
        exit(1)
    target_addr = config["target_addr"]

if "target_port" in config:
    if (type(config["target_port"]) is not str):
        print("{}: Value type must be string: target_port = {}".format(PROGRAM_NAME, config["target_port"]))
        exit(1)
    target_port = config["target_port"]

if "wrap_command_line" in config:
    if (type(config["wrap_command_line"]) is not list):
        print("{}: Value type must be list: wrap_command_line = {}".format(PROGRAM_NAME, config["wrap_command_line"]))
        exit(1)

    for e in config["wrap_command_line"]:
        if (type(e) is not str):
            print("{}: Value type must be string: wrap_command_line = [..., {} ,...]".format(PROGRAM_NAME, e))
            exit(1)

    wrap_command_line = config["wrap_command_line"]

# Sets default values for positional arguments.

if mode is None:
    mode = MODE_NORMAL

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
        print(f"{PROGRAM_NAME}: wrap_command_line must not be specified with normal mode")
        exit(1)

if mode == MODE_WRAP:
    if target_addr is not None:
        print(f"{PROGRAM_NAME}: target_addr must not be specified with wrap mode")
        exit(1)

    if wrap_command_line is None:
        print(f"{PROGRAM_NAME}: wrap_command_line must be specified with wrap mode")
        exit(1)

# Makes a command line which is passed to real websockify.

argv = []

if "options" in config:
    if type(config["options"]) is not dict:
        print(f"{PROGRAM_NAME}: options is reserved for table [options]")
        exit(1)

    for key, value in config["options"].items():
        if len(key) == 1:
            kk = "-" + key
        else:
            kk = "--" + key

        if type(value) is str:
            argv.append(kk)
            argv.append(value)

        elif type(value) is bool:
            if value is False:
                print(f"{PROGRAM_NAME}: Boolean value must be true: options.{key} = {value}")
                exit(1)

            argv.append(kk)

        else:
            print(f"{PROGRAM_NAME}: Unknown value type: options.{key} = {value}")
            exit(1)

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

# Executes real websockify.

os.execv(WEBSOCKIFY_PATH, [WEBSOCKIFY_PATH] + argv)
