#!/usr/bin/python3

class WebsockifyCommandLine:
    def __init__(self):
        self.source_addr = None # None or str
        self.source_port = None # None or str
        self.target_addr = None # None or str
        self.target_port = None # None or str
        self.wrap_command_line = None # None or [str]
        self.options = {} # {str: str or None}

    def validate(self):
        if self.source_port is None and self.source_addr is not None:
            return (1, "source_addr must not be specified without source_port")

        if self.target_port is None and self.target_addr is not None:
            return (1, "target_addr must not be specified without target_port")

        if self.target_addr is None and self.target_port is not None:
            return (1, "taregt_port must not be specified without taregt_addr")
            
        if self.wrap_command_line is not None and self.target_addr is not None:
            return (1, "target_addr must not be specified with wrap_command_line")

        return (0, None)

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
