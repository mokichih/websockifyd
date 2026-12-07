#!/usr/bin/python3

import argparse
import os
import sys
import tomllib

DEFAULT_WEBSOCKIFY_PATH = "/usr/bin/websockify"
PROGRAM_NAME = "websockifyd"

# Exception: OSError, tomllib.TOMLDecodeError

def load_toml_config_file(path):
    with open(path, mode="rb") as f:
        config = tomllib.load(f)

    return config

class WebsockifyCommandLine:
    def __init__(self):
        self.source_addr = None # None or str
        self.source_port = None # None or str
        self.target_addr = None # None or str
        self.target_port = None # None or str
        self.wrap_command_line = None # None or [str]
        self.options = {} # {str: str or None}

    # Pre-condition: True
    # Exception: Not thrown

    def validate(self):
        if self.source_port is None and self.source_addr is not None:
            return (1, "source_addr must not be specified without source_port")

        if self.target_port is None and self.target_addr is not None:
            return (1, "target_addr must not be specified without target_port")

        if self.target_addr is None and self.target_port is not None:
            return (1, "target_port must not be specified without target_addr")
            
        if self.wrap_command_line is not None and self.target_addr is not None:
            return (1, "target_addr must not be specified with wrap_command_line")

        return (0, None)

    # Pre-condition: self.validate()[0] == 0
    # Exception: Not thrown

    def make_argument_list(self):
        argv = []

        for key, value in self.options.items():
            if len(key) == 1:
                kk = "-" + key
            else:
                kk = "--" + key

            argv.append(kk)

            if type(value) is str:
                argv.append(value)

        if self.source_addr is not None and self.source_port is not None:
            source = self.source_addr + ":" + self.source_port
        elif self.source_addr is None and self.source_port is not None:
            source = self.source_port
        else:
            source = None

        if self.target_addr is not None:
            target = self.target_addr + ":" + self.target_port
        else:
            target = None

        if self.wrap_command_line is None:
            if source is not None:
                argv.append(source)
            if target is not None:
                argv.append(target)

        elif self.wrap_command_line is not None:
            if source is not None:
                argv.append(source)
            argv.append("--")
            argv.extend(self.wrap_command_line)

        return argv

# Pre-condition: config is returned by tomllib
# Exception: Not thrown

def parse_toml_config(config, command_line):
    for key, value in config.items():
        if key == "source_addr":
            if type(value) is not str:
                return (1, f"source_addr must be string: {key} = {value}")
            command_line.source_addr = value
        elif key == "source_port":
            if type(value) is not str:
                return (1, f"source_port must be string: {key} = {value}")
            command_line.source_port = value
        elif key == "target_addr":
            if type(value) is not str:
                return (1, f"target_addr must be string: {key} = {value}")
            command_line.target_addr = value
        elif key == "target_port":
            if type(value) is not str:
                return (1, f"target_port must be string: {key} = {value}")
            command_line.target_port = value
        elif key == "wrap_command_line":
            if type(value) is not list:
                return (1, f"wrap_command_line must be array: {key} = {value}")
            for e in value:
                if type(e) is not str:
                    return (1, f"wrap_command_line's element must be string: wrap_command_line = [..., {e}, ...]")
            command_line.wrap_command_line = value.copy()
        elif key == "options":
            cl_options = {}
            if type(value) is not dict:
                return (1, f"options is reserved for [options]: {key} = {value}")
            for k, v in value.items():
                if type(v) is str:
                    cl_options[k] = v
                elif type(v) is bool:
                    if v is False:
                        return (1, f"Boolean option must not be false: [options].{k} = {v}")
                    cl_options[k] = None
                else:
                    return (1, f"Option must be string or boolean true: [options].{k} = {v}")
            command_line.options = cl_options
        else:
            return (1, f"Unknown option: {key} = {value}")

    return (0, None)

# Exception: OSError

def execute_websockify(path, argv):
    os.execv(path, [path] + argv)

def dry_run_websockify(path, argv):
    print([path] + argv)

def main():
    arg_parser = argparse.ArgumentParser(prog=PROGRAM_NAME, allow_abbrev=False)

    arg_parser.add_argument("--parse-only", action="store_true", help="only parse config file, and exit")
    arg_parser.add_argument("--validate-only", action="store_true", help="only parse config file, validate command line, and exit")
    arg_parser.add_argument("--dry-run", action="store_true", help="show constructed command line instead of executing websockify")
    arg_parser.add_argument("--websockify-path", action="store", default=DEFAULT_WEBSOCKIFY_PATH, help="path of websockify binary")
    arg_parser.add_argument("config_file", action="store", help="path of config file")

    args = arg_parser.parse_args()

    try:
        config = load_toml_config_file(args.config_file)
    except OSError as e:
        print(f"{PROGRAM_NAME}: loading TOML config file: {e}", file=sys.stderr)
        sys.exit(1)
    except tomllib.TOMLDecodeError as e:
        print(f"{PROGRAM_NAME}: loading TOML config file: {e}", file=sys.stderr)
        sys.exit(1)

    command_line = WebsockifyCommandLine()

    (code, message) = parse_toml_config(config, command_line)
    if code:
        print(f"{PROGRAM_NAME}: parsing TOML config: {message}", file=sys.stderr)
        sys.exit(1)

    if args.parse_only:
        sys.exit(0)

    (code, message) = command_line.validate()
    if code:
        print(f"{PROGRAM_NAME}: command line validation: {message}", file=sys.stderr)
        sys.exit(1)

    if args.validate_only:
        sys.exit(0)

    argv = command_line.make_argument_list()

    if args.dry_run:
        dry_run_websockify(args.websockify_path, argv)
    else:
        try:
            execute_websockify(args.websockify_path, argv)
        except OSError as e:
            print(f"{PROGRAM_NAME}: websockify execution: {e}", file=sys.stderr)
            sys.exit(1)

    sys.exit(0)

if __name__ == "__main__":
    main()
