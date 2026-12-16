"""Audit one reduced MCP tools/list traversal without contacting a server."""
import json
import sys


class Gap(ValueError):
    pass


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError()
    return obj


def audit(pages):
    if not isinstance(pages, list) or not pages:
        raise ValueError()
    seen, names = set(), set()
    expected = None
    for i, page in enumerate(pages, 1):
        if not isinstance(page, dict) or set(page) - {'cursor', 'nextCursor', 'tools'}:
            raise ValueError()
        for key in ('cursor', 'nextCursor'):
            if key in page and not isinstance(page[key], str):
                raise ValueError()
        tools = page.get('tools')
        if not isinstance(tools, list) or any(not isinstance(t, str) or not t for t in tools):
            raise ValueError()
        if i > 1 and expected is None:
            raise Gap(f'page {i}: extra page after end')
        if page.get('cursor') != expected:
            raise Gap(f'page {i}: unexpected request cursor')
        for name in tools:
            if name in names:
                raise Gap(f'page {i}: repeated tool name')
            names.add(name)
        expected = page.get('nextCursor')
        if expected is not None:
            if expected in seen:
                raise Gap(f'page {i}: repeated continuation')
            seen.add(expected)
    if expected is not None:
        raise Gap(f'page {i}: missing continuation')
    return {'pages': len(pages), 'tools': len(names)}


def main():
    try:
        if len(sys.argv) != 2:
            raise ValueError()
        with open(sys.argv[1], 'rb') as source:
            raw = source.read(1048577)
        if len(raw) > 1048576:
            raise ValueError()
        print(json.dumps(audit(json.loads(raw.decode('utf-8'), object_pairs_hook=unique))))
    except Gap as issue:
        print(issue, file=sys.stderr)
        return 1
    except (OSError, ValueError, RecursionError):
        print('Expected one UTF-8 JSON page array (1 MiB maximum). See README.', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
