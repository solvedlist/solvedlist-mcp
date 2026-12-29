import argparse
import collections
import contextlib
import csv
import datetime as dt
import decimal
import gzip
import io
import itertools
import json
import math
import re
import shlex
import sqlite3 as db
import sys
import urllib.parse as url

if not __debug__:
    raise RuntimeError("Run without -O")
checks = []


def check(title, bad, good):
    if not bad or not good:
        raise AssertionError(title)
    checks.append(title)


def raises(t, f, *a, **kw):
    try:
        f(*a, **kw)
    except t:
        return True
    return False


s = '"a,b",c'
check(
    "CSV quoted commas split under QUOTE_NONE: use normal quote handling",
    len(next(csv.reader([s], quoting=csv.QUOTE_NONE))) == 3,
    next(csv.reader([s])) == ["a,b", "c"],
)
f = io.StringIO()
csv.writer(f).writerow(["x"])
g = io.StringIO()
csv.writer(g, lineterminator="\n").writerow(["x"])
check(
    "CSV byte diff on Unix: set writer line terminator for LF-only consumer",
    f.getvalue() == "x\r\n",
    g.getvalue() == "x\n",
)
s = "a,a\n1,2"
check(
    "DictReader overwrites duplicate headers: reject duplicates before reading",
    next(csv.DictReader(io.StringIO(s))) == {"a": "2"},
    len(set(next(csv.reader(io.StringIO(s))))) < 2,
)
x = csv.field_size_limit()
s = "x" * (x + 1)
bad = raises(csv.Error, next, csv.reader([s]))
csv.field_size_limit(x + 1)
try:
    check(
        "CSV field limit: bound trusted input and restore process setting",
        bad,
        next(csv.reader([s])) == [s],
    )
finally:
    csv.field_size_limit(x)
s = b"\xef\xbb\xbfkey\n1"
first = lambda enc: next(csv.DictReader(io.StringIO(s.decode(enc))))
check(
    "BOM in first CSV key: decode as utf-8-sig",
    "key" not in first("utf8"),
    first("utf-8-sig")["key"] == "1",
)
s = 'x\n"open'
check(
    "Unterminated quoted CSV silently accepted: enable strict dialect parsing",
    len(list(csv.reader(io.StringIO(s)))) == 2,
    raises(csv.Error, list, csv.reader(io.StringIO(s), strict=True)),
)
check(
    "NaN emitted as nonstandard JSON: fail early with allow_nan=False",
    json.dumps(math.nan) == "NaN",
    raises(ValueError, json.dumps, math.nan, allow_nan=False),
)
s = '{"x":1,"x":2}'
check(
    "Duplicate JSON object members collapse: inspect object_pairs_hook before dict conversion",
    json.loads(s) == {"x": 2},
    json.loads(s, object_pairs_hook=list) == [("x", 1), ("x", 2)],
)
s = '{"x":1}\n{"x":2}'
check(
    "JSON Extra data on NDJSON: parse one complete record per line",
    raises(json.JSONDecodeError, json.loads, s),
    [json.loads(l)["x"] for l in s.splitlines()] == [1, 2],
)
s = "1.00000000000000001"
check(
    "JSON fractional precision loss: parse_float=Decimal",
    json.loads(s) == 1,
    json.loads(s, parse_float=decimal.Decimal) == decimal.Decimal(s),
)
check(
    "Mixed integer and string keys break JSON sort_keys: normalize disjoint names",
    raises(TypeError, json.dumps, {1: 0, "b": 1}, sort_keys=True),
    json.dumps({"1": 0, "b": 1}, sort_keys=True) == '{"1": 0, "b": 1}',
)
check(
    "Leading BOM rejected in JSON text: decode bytes with utf-8-sig",
    raises(json.JSONDecodeError, json.loads, "\ufeff{}"),
    json.loads(b"\xef\xbb\xbf{}".decode("utf-8-sig")) == {},
)
c = db.connect(":memory:")
e = c.execute
e("create table t(x integer unique)")
bad = raises(db.IntegrityError, c.executemany, "insert into t values(?)", [(1,), (1,)])
bad = bad and e("select count(*) from t").fetchone() == (1,)
c.rollback()
check(
    "SQLite executemany partial writes after duplicate: explicit rollback in transactional mode",
    bad,
    e("select count(*) from t").fetchone() == (0,),
)
check(
    "SQLite SELECT rowcount is not a result count: query COUNT(*)",
    e("select * from t").rowcount == -1,
    e("select count(*) from t").fetchone() == (0,),
)
x = 2**63
check(
    "SQLite binding above signed 64-bit: use decimal text for opaque identifiers",
    raises(OverflowError, e, "select ?", (x,)),
    e("select ?,typeof(?)", (str(x), str(x))).fetchone() == (str(x), "text"),
)
e("pragma foreign_keys=off")
e("begin")
e("pragma foreign_keys=on")
bad = e("pragma foreign_keys").fetchone() == (0,)
c.rollback()
e("pragma foreign_keys=on")
check(
    "SQLite foreign_keys ignored inside transaction: enable before BEGIN",
    bad,
    e("pragma foreign_keys").fetchone() == (1,),
)
check(
    "SQLite string is treated as many bind values: pass a one-item tuple",
    raises(db.ProgrammingError, e, "select ?", ("abc")),
    e("select ?", ("abc",)).fetchone() == ("abc",),
)
cur = c.cursor()
c.row_factory = db.Row
check(
    "SQLite row_factory set too late: create a fresh cursor",
    type(cur.execute("select 1 as n").fetchone()) == tuple,
    e("select 1 as n").fetchone()["n"] == 1,
)
c.close()
p = argparse.ArgumentParser()
p.add_argument("n", type=float)
with contextlib.redirect_stderr(io.StringIO()):
    check(
        "argparse negative scientific notation treated as option: insert -- before positional",
        raises(SystemExit, p.parse_args, ["-1e-3"]),
        p.parse_args(["--", "-1e-3"]).n == -0.001,
    )
p = argparse.ArgumentParser()
p.add_argument("--flag", type=bool)
g = argparse.ArgumentParser()
g.add_argument("--flag", action=argparse.BooleanOptionalAction)
check(
    "argparse type=bool treats false as true: use paired flags",
    p.parse_args(["--flag", "false"]).flag,
    g.parse_args(["--no-flag"]).flag is False,
)
p = argparse.ArgumentParser()
p.add_argument("--output")
g = argparse.ArgumentParser(allow_abbrev=False)
g.add_argument("--output")
check(
    "parse_known_args consumes prefix meant for another CLI: disable abbreviation",
    p.parse_known_args(["--out", "x"])[1] == [],
    g.parse_known_args(["--out", "x"])[1] == ["--out", "x"],
)
s = 'a "b c"'
check(
    "POSIX CLI split loses quoted groups: shlex.split for trusted POSIX syntax",
    len(s.split()) == 3,
    shlex.split(s) == ["a", "b c"],
)
s = "a=1&a=2"
check(
    "Repeated URL parameters lost in dict: keep parse_qs lists",
    dict(url.parse_qsl(s))["a"] == "2",
    url.parse_qs(s)["a"] == ["1", "2"],
)
check(
    "URL encode sequence as repeated query fields: doseq=True",
    "%5B" in url.urlencode({"a": [1, 2]}),
    url.urlencode({"a": [1, 2]}, doseq=True) == "a=1&a=2",
)
check(
    "URL blank fields missing: request keep_blank_values",
    url.parse_qs("x=") == {},
    url.parse_qs("x=", keep_blank_values=True) == {"x": [""]},
)
check(
    "Percent-encoded path plus sign becomes space: unquote not unquote_plus",
    url.unquote_plus("x+y%20z") == "x y z",
    url.unquote("x+y%20z") == "x+y z",
)
check(
    "Python zip silently drops unmatched rows: fully consume strict zip",
    len(list(zip([1, 2], [3]))) == 1,
    raises(ValueError, list, zip([1, 2], [3], strict=True)),
)
s = "aba"
check(
    "itertools.groupby repeats keys: sort before grouping when order is irrelevant",
    len(list(itertools.groupby(s))) == 3,
    [(k, len(list(v))) for k, v in itertools.groupby(sorted(s))]
    == [("a", 2), ("b", 1)],
)
a = dict.fromkeys("ab", [])
a["a"].append(1)
b = {k: [] for k in "ab"}
b["a"].append(1)
check(
    "fromkeys mutable list shared across keys: use a comprehension",
    a["b"] == [1],
    b["b"] == [],
)
check(
    "Counter subtraction discards negative balances: use subtract in place",
    not (collections.Counter("a") - collections.Counter("aa")),
    (lambda c: (c.subtract("aa"), c["a"])[1])(collections.Counter("a")) == -1,
)
check(
    "timedelta.seconds omits full days: use total_seconds",
    dt.timedelta(days=1, seconds=1).seconds == 1,
    dt.timedelta(days=1, seconds=1).total_seconds() == 86401,
)
check(
    "Leap day without year fails strptime: supply explicit leap year for month-day validation",
    raises(ValueError, dt.datetime.strptime, "02-29", "%m-%d"),
    dt.datetime.strptime("2000-02-29", "%Y-%m-%d").day == 29,
)
check(
    "Regex dollar matches before trailing newline: fullmatch for complete field",
    bool(re.match("^abc$", "abc\n")),
    re.fullmatch("abc", "abc\n") is None,
)
check(
    "Naive gzip comparison differs by timestamp: pin mtime for same runtime",
    gzip.compress(b"a", mtime=1) != gzip.compress(b"a", mtime=2),
    gzip.compress(b"a", mtime=0) == gzip.compress(b"a", mtime=0),
)
print(
    json.dumps(
        dict(python=sys.version.split()[0], sqlite=db.sqlite_version, passed=checks),
        indent=2,
    )
)
