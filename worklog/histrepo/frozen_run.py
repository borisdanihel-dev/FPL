"""worklog/histrepo/frozen_run.py - the comparison's driver (prereg/histrepo.md, "The comparison").

Runs one tool's own main(argv) from a clean clone with the clock fixed. The two runs of a pair (PC copy, committed
copy) then differ in --hist alone. datetime.datetime is replaced in the datetime module before any module of the
clone is imported, so every later `from datetime import datetime`, top-level or inside a function, reads the fixed
instant. Nothing in the clone is edited. Standard library only.

    python -I frozen_run.py --code DIR --now YYYY-MM-DDTHH:MM:SSZ --tool gw_pass|planner_live -- <the tool's argv>

--now none runs with the real clock (the control run).
"""
import datetime as _dt
import importlib
import os
import sys


def main():
    argv = sys.argv[1:]
    sep = argv.index("--")
    opts, rest = argv[:sep], argv[sep + 1:]

    def get(name):
        return opts[opts.index(name) + 1]
    code = os.path.abspath(get("--code"))
    stamp = get("--now")
    if stamp != "none":
        ts = _dt.datetime.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=_dt.timezone.utc).timestamp()

        class Frozen(_dt.datetime):
            @classmethod
            def now(cls, tz=None):
                return cls.fromtimestamp(ts, tz)            # the real now()'s meaning, at the fixed instant

            @classmethod
            def utcnow(cls):
                return cls.fromtimestamp(ts, _dt.timezone.utc).replace(tzinfo=None)
        _dt.datetime = Frozen
    sys.path.insert(0, code)
    sys.path.insert(0, os.path.join(code, "tools"))
    tool = get("--tool")
    if tool not in ("gw_pass", "planner_live"):
        sys.exit(f"--tool {tool}: only gw_pass and planner_live")
    mod = importlib.import_module(tool)
    if not os.path.abspath(mod.__file__).startswith(code):
        sys.exit(f"{tool} was imported from {mod.__file__}, not from {code}")
    return mod.main(rest)


if __name__ == "__main__":
    sys.exit(main())
