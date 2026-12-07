# websockifyd

websockifyd is a thin, configurable wrapper for websockify, that enables running multiple instances of websockify through systemd with static config files.

## Getting started

Writing config files is very easy:

    # instance1.toml
    
    source_port = "9901"
    target_addr = "127.0.0.1"
    target_port = "5901"

and then:

    websockifyd.py instance1.toml

Now, you can see websockify is listening on port 9901 as usual!

## Features

- TOML for config files
- All upstream websockify features are seamlessly supported
- No additional layer, just one python script
- Your desired service managers can be easily adapted

## Learning the basics

### TL;DR

If you know websockify's command line options, it's easy to write websockifyd's config files.

Upstream websockify has basically the following synopsis:

    websockify [options] [source_addr:]source_port target_addr:target_port
    websockify [options] [source_addr:]source_port -- WRAP_COMMAND_LINE

Five positional arguments

    source_addr, source_port, target_addr, target_port, WRAP_COMMAND_LINE

can be specified in config file as follows:

    source_addr = "127.0.0.1"
    source_port = "9901"
    target_addr = "127.0.0.1"
    target_port = "5901"

To use WRAP_COMMAND_LINE, specify your desired `wrap_command_line`:

    source_addr = "127.0.0.1"
    source_port = "9901"
    wrap_command_line = ["vncserver", "-geometry", "1024x768", ":1"]

As usual, `source_addr` can be omitted:

    source_port = "9901"
    target_addr = "127.0.0.1"
    target_port = "5901"

Commenting out is done by `#`:

    # target_port = "7777777"
    target_port = "777" # Yes, you are destined!

### Specifying options

Upstream websockify offers tremendous command line options as shown in man page.

To specify these options in websockifyd, use `[options]`:

    source_port = "9901"
    target_addr = "127.0.0.1"
    target_port = "5901"

    [options]
    cert = "/etc/letsencrypt/examfullchain.pem"
    key = "privkey.pem"
    ssl-only = true

Any websockify command line options (except five positional arguments, described above) can be specified in `[options]` table.

Key names are determined by removing preceding `--` or `-`:

| Upstream | websockifyd |
| --- | --- |
| --cert | cert |
| --key | key |
| --ssl-only | ssl-only |
| --record | record |
| --daemon | daemon |
| -D | D |
| --verbose | verbose |
| -V | V |

### Value types

You may have noticed `ssl-only` is assigned `boolean true`, whereas all other options are assigned `string`.

That's right. In almost everywhere, websockifyd accepts only `boolean true` and `string` as value of config file entries.

It's not limited to `[options]`, where five positional arguments (source_addr, source_port, target_addr, target_port, WRAP_COMMAND_LINE) also accept only `string`.

That means:

    source_port = "9901" # correct
    source_port = 9901 # incorrect

    daemon = true # correct
    daemon = "true" # incorrect
    daemon = false # incorrect

Especially, specifying `boolean false` as a value is incorrect as shown above. You cannot "cancel out" previous `xxx = true` by `xxx = false`.

### A few exceptions

`boolean true` and `string` is the golden rule, but one exception, `wrap_command_line` accepts `list of string`:

    source_addr = "127.0.0.1"
    source_port = "9901"
    wrap_command_line = ["vncserver", "-geometry", "1024x768", ":1"]

