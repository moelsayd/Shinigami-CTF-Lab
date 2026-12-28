#!/usr/bin/env python3
"""Minimal, deliberately unsafe YAML subset for room63 (standard library only).

It exists because the room ships `yaml.load(..., Loader=yaml.Loader)` and PyYAML
is a third-party package. What this loader keeps is the part that matters for
the lab: the `!!python/object/apply:` tag really imports the named callable and
really calls it with the given arguments.

Supported:
  - `!!python/object/apply:module.function [arg, arg, ...]`
  - plain `key: value` mappings, lists written as `- item`
  - quoted strings, integers, booleans
Anything else raises MiniYamlError, which is what a strict parser would do.
"""
import importlib
import json


class MiniYamlError(Exception):
    pass


def _literal(token):
    t = token.strip()
    if not t:
        return None
    if (t[0] == t[-1]) and t[0] in "\"'":
        return t[1:-1]
    low = t.lower()
    if low in ("true", "yes", "on"):
        return True
    if low in ("false", "no", "off"):
        return False
    if low in ("null", "~", "none"):
        return None
    try:
        return int(t)
    except ValueError:
        pass
    try:
        return float(t)
    except ValueError:
        pass
    return t


def _split_args(body):
    args, cur, quote = [], "", None
    for ch in body:
        if quote:
            cur += ch
            if ch == quote:
                quote = None
        elif ch in "\"'":
            quote = ch
            cur += ch
        elif ch == ",":
            args.append(cur)
            cur = ""
        else:
            cur += ch
    if cur.strip():
        args.append(cur)
    return [_literal(a) for a in args]


def _resolve(path):
    module_name, _, func_name = path.rpartition(".")
    if not module_name:
        raise MiniYamlError("tag needs module.function")
    module = importlib.import_module(module_name)
    try:
        return getattr(module, func_name)
    except AttributeError:
        raise MiniYamlError("no such callable: %s" % path)


def load(text):
    if isinstance(text, bytes):
        text = text.decode("utf-8", "replace")
    text = text.strip()
    if not text:
        raise MiniYamlError("empty document")

    if text.startswith("!!python/object/apply:"):
        rest = text[len("!!python/object/apply:"):].strip()
        if "[" in rest:
            target, _, tail = rest.partition("[")
            raw = "[" + tail
            try:
                parsed = json.loads(raw)
                args = parsed if isinstance(parsed, list) else [parsed]
            except Exception:
                args = _split_args(tail.rstrip().rstrip("]"))
        else:
            target, args = rest, []
        func = _resolve(target.strip())
        return func(*args)

    if text.startswith("- "):
        return [_literal(line[2:]) for line in text.splitlines() if line.strip().startswith("- ")]

    out = {}
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if ":" not in line:
            raise MiniYamlError("unsupported line: %s" % line[:40])
        key, value = line.split(":", 1)
        out[key.strip()] = _literal(value)
    return out
