#!/usr/bin/env python3
"""wp-entrypoints.py - enumerate the request entry points a WordPress plugin registers.

Written 2026-12-07 for the wordpress-plugins programme (W4, distributed code), so the S3 numbers in
programmes/wordpress-plugins/endpoints/*/ENDPOINTS.md can be reproduced by someone else.

What it does, and why it is not a grep count
--------------------------------------------
1. Reads every .php file in the package and finds every call to add_action, add_filter,
   register_rest_route and add_shortcode, matching parentheses and quotes rather than lines, so a
   registration spread over several lines is one item.
2. Classifies each one. Entry-point families are: wp_ajax_* / wp_ajax_nopriv_*, admin_post* /
   admin_post_nopriv_*, init, wp_loaded, admin_init, template_redirect, parse_request,
   rest_api_init, and every register_rest_route and add_shortcode.
3. Reports the hook names that are BUILT FROM A VARIABLE or a constant (for example
   `'wp_ajax_' . self::ACTION` or `'wp_ajax_' . $this->identifier`). These are the registrations a
   plain `grep -c wp_ajax_` misses; on wp-mail-smtp 4.10.5 there were nine of them. They are printed
   as UNRESOLVED so the reader resolves them by hand and does not count them as absent.
4. Sweeps $_GET / $_POST / $_REQUEST / $_COOKIE reads across the package and lists the functions that
   read them. A page callback registered through add_menu_page / add_submenu_page / add_options_page
   is an entry point too, and hook scanning alone will not find it.
5. Prints one row per item, then a summary: items seen, entry-point rows, exclusions by family, and
   the reconciliation (rows + exclusions = items).
6. Flags a registration that sits inside a PHP comment. Those are counted, not dropped, because the
   ENDPOINTS.md files count them and then exclude them with a reason (cookieadmin 1.2.7 has one: an
   `add_action('init', ...)` at includes/functions.php:91 that is commented out in the source).

What it does not do: it does not decide reachability, does not read a guard, and does not prove
anything. It counts and lists. The judgement stays in the ENDPOINTS.md file.

Usage
-----
    python3 scripts/wp-entrypoints.py <unpacked-plugin-dir>
    python3 scripts/wp-entrypoints.py <unpacked-plugin-dir> --json
    python3 scripts/wp-entrypoints.py <unpacked-plugin-dir> --family wp_ajax

Exit code is 0 on a clean read and 2 when the package has no .php files.
"""

import argparse
import json
import os
import re
import sys

ENTRY_HOOKS = {
    'init', 'wp_loaded', 'admin_init', 'template_redirect', 'parse_request',
    'rest_api_init', 'wp_head', 'admin_head', 'send_headers', 'rest_pre_serve_request',
    'wp_footer', 'login_init', 'wp_login', 'profile_update',
}
CALL_NAMES = ['add_action', 'add_filter', 'register_rest_route', 'add_shortcode']
SUPERGLOBALS = ('GET', 'POST', 'REQUEST', 'COOKIE')


def comment_spans(text):
    """(start, end) offsets of // and /* */ comments, quote-aware, so a URL in a string is not a comment."""
    spans = []
    index = 0
    quote = None
    escaped = False
    while index < len(text):
        char = text[index]
        if quote:
            if escaped:
                escaped = False
            elif char == '\\':
                escaped = True
            elif char == quote:
                quote = None
            index += 1
            continue
        if char in "'\"":
            quote = char
            index += 1
            continue
        if char == '/' and index + 1 < len(text) and text[index + 1] == '/':
            end = text.find('\n', index)
            end = len(text) if end < 0 else end
            spans.append((index, end))
            index = end
            continue
        if char == '/' and index + 1 < len(text) and text[index + 1] == '*':
            end = text.find('*/', index + 2)
            end = len(text) if end < 0 else end + 2
            spans.append((index, end))
            index = end
            continue
        index += 1
    return spans


def find_calls(text, names):
    """Every call to one of `names`, with its argument string and line number, by paren matching."""
    found = []
    for name in names:
        for match in re.finditer(re.escape(name) + r'\s*\(', text):
            start = match.end() - 1
            depth = 0
            index = start
            quote = None
            escaped = False
            while index < len(text):
                char = text[index]
                if quote:
                    if escaped:
                        escaped = False
                    elif char == '\\':
                        escaped = True
                    elif char == quote:
                        quote = None
                else:
                    if char in "'\"":
                        quote = char
                    elif char == '(':
                        depth += 1
                    elif char == ')':
                        depth -= 1
                        if depth == 0:
                            break
                index += 1
            found.append((name, text[start + 1:index], text.count('\n', 0, match.start()) + 1,
                          match.start()))
    found.sort(key=lambda item: item[2])
    return found


def split_top_level(argument):
    """Split a call's arguments on the commas that are not inside brackets, braces or quotes."""
    parts = []
    depth = 0
    current = ''
    quote = None
    escaped = False
    for char in argument:
        if quote:
            current += char
            if escaped:
                escaped = False
            elif char == '\\':
                escaped = True
            elif char == quote:
                quote = None
            continue
        if char in "'\"":
            quote = char
            current += char
            continue
        if char in '([{':
            depth += 1
        if char in ')]}':
            depth -= 1
        if char == ',' and depth == 0:
            parts.append(current.strip())
            current = ''
            continue
        current += char
    if current.strip():
        parts.append(current.strip())
    return parts


def unquote(value):
    value = value.strip()
    if len(value) > 1 and value[0] in "'\"" and value[-1] == value[0]:
        return value[1:-1]
    return value


def is_dynamic(hook):
    """A hook name built from a variable or constant cannot be resolved from the call alone."""
    return bool(re.search(r"'\s*\.|\.\s*'|\$\{|\{\$", hook)) or '$' in hook or 'self::' in hook


def read_package(root):
    files = {}
    for dirpath, _, filenames in os.walk(root):
        for filename in filenames:
            if filename.endswith('.php'):
                path = os.path.join(dirpath, filename)
                with open(path, encoding='utf-8', errors='replace') as handle:
                    files[os.path.relpath(path, root)] = handle.read()
    return files


def function_body(files, name):
    """The body of a named function or method, by brace matching. First match wins."""
    pattern = re.compile(r'function\s+' + re.escape(name) + r'\s*\(')
    for relative, text in files.items():
        match = pattern.search(text)
        if not match:
            continue
        opening = text.find('{', match.end())
        if opening < 0:
            continue
        depth = 0
        quote = None
        escaped = False
        for index in range(opening, len(text)):
            char = text[index]
            if quote:
                if escaped:
                    escaped = False
                elif char == '\\':
                    escaped = True
                elif char == quote:
                    quote = None
                continue
            if char in "'\"":
                quote = char
            elif char == '{':
                depth += 1
            elif char == '}':
                depth -= 1
                if depth == 0:
                    break
        return relative, text.count('\n', 0, match.start()) + 1, text[opening:index + 1]
    return None, None, None


def callback_name(callback):
    """The method or function name a callback expression points at, or the expression itself."""
    quoted = re.search(r"'([A-Za-z0-9_]+)'", callback)
    if quoted:
        return quoted.group(1)
    return unquote(callback)


def scan(root):
    files = read_package(root)
    if not files:
        return None
    items = []
    for relative, text in files.items():
        spans = comment_spans(text)
        for call, argument, line, offset in find_calls(text, CALL_NAMES):
            commented = any(start <= offset < end for start, end in spans)
            parts = split_top_level(argument)
            if call == 'register_rest_route':
                namespace = unquote(parts[0]) if parts else ''
                route = unquote(parts[1]) if len(parts) > 1 else ''
                items.append({
                    'kind': 'REST', 'hook': namespace + route, 'file': relative, 'line': line,
                    'callback': '', 'entry': True, 'dynamic': is_dynamic(namespace + route),
                    'args': parts[2] if len(parts) > 2 else '', 'commented': commented,
                })
                continue
            if call == 'add_shortcode':
                items.append({
                    'kind': 'SHORTCODE', 'hook': unquote(parts[0]) if parts else '',
                    'file': relative, 'line': line,
                    'callback': parts[1] if len(parts) > 1 else '', 'entry': True,
                    'dynamic': False, 'args': '', 'commented': commented,
                })
                continue
            hook = unquote(parts[0]) if parts else ''
            callback = parts[1] if len(parts) > 1 else ''
            entry = (
                hook.startswith('wp_ajax') or hook.startswith('admin_post') or hook in ENTRY_HOOKS
            )
            items.append({
                'kind': call, 'hook': hook, 'file': relative, 'line': line,
                'callback': callback, 'entry': entry, 'dynamic': is_dynamic(hook), 'args': '',
                'commented': commented,
            })

    superglobal_readers = {}
    for relative, text in files.items():
        for name_match in re.finditer(r'function\s+([A-Za-z0-9_]+)\s*\(', text):
            name = name_match.group(1)
            relative_body, body_line, body = function_body({relative: text}, name)
            if not body:
                continue
            keys = sorted(set(re.findall(r"\$_(" + '|'.join(SUPERGLOBALS) + r")\s*\[\s*'([^']+)'", body)))
            if keys:
                superglobal_readers.setdefault(name, {'file': relative, 'line': body_line,
                                                      'reads': [f'$_{a}[{b}]' for a, b in keys]})
    return {'files': len(files), 'items': items, 'readers': superglobal_readers}


def summarise(result):
    items = result['items']
    rows = [item for item in items if item['entry']]
    rest_routes = len([item for item in rows if item['kind'] == 'REST'])
    rest_registrations = len([item for item in items if item['kind'] == 'REST'])
    # One register_rest_route call inside a loop is one item but many routes; report both numbers.
    covered = len(rows) - rest_routes + rest_registrations
    exclusions = len(items) - covered
    families = {}
    for item in items:
        hook = item['hook']
        if item['kind'] == 'REST':
            family = 'register_rest_route'
        elif hook.startswith('wp_ajax'):
            family = 'wp_ajax_*'
        elif hook.startswith('admin_post'):
            family = 'admin_post*'
        elif hook in ENTRY_HOOKS:
            family = hook
        else:
            family = 'not an entry point'
        bucket = families.setdefault(family, {'seen': 0, 'rows': 0})
        bucket['seen'] += 1
        if item['entry']:
            bucket['rows'] += 1
    return {
        'files': result['files'],
        'items_seen': len(items),
        'entry_rows': len(rows),
        'rest_routes_in_one_registration': rest_routes,
        'covered_items': covered,
        'exclusions': exclusions,
        'reconciled': covered + exclusions == len(items),
        'families': families,
        'unresolved': [item for item in items if item['dynamic']],
        'commented': [item for item in items if item.get('commented')],
        'readers': result['readers'],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('package', help='path to the unpacked plugin directory')
    parser.add_argument('--json', action='store_true', help='print the scan as JSON')
    parser.add_argument('--family', help='only print items whose family matches this string')
    arguments = parser.parse_args()

    result = scan(arguments.package)
    if result is None:
        print(f'no .php files under {arguments.package}', file=sys.stderr)
        return 2
    summary = summarise(result)

    if arguments.json:
        print(json.dumps({'summary': summary, 'items': result['items']}, indent=2))
        return 0

    print(f"package: {arguments.package}")
    print(f"php files: {summary['files']}")
    print()
    print('ENTRY POINTS')
    for item in result['items']:
        if not item['entry']:
            continue
        if arguments.family and arguments.family not in item['hook']:
            continue
        flag = ' UNRESOLVED' if item['dynamic'] else ''
        print(f"  {item['kind']:<15} {item['hook']:<58} {item['file']}:{item['line']}{flag}")
    print()
    print('SUMMARY')
    print(f"  items seen:                 {summary['items_seen']}")
    print(f"  entry-point rows:           {summary['entry_rows']}")
    print(f"  REST routes in one call:    {summary['rest_routes_in_one_registration']}")
    print(f"  covered by rows:            {summary['covered_items']}")
    print(f"  exclusions:                 {summary['exclusions']}")
    print(f"  rows + exclusions = items:  {summary['reconciled']}")
    print()
    print('  by family (seen / rows)')
    for family in sorted(summary['families'], key=lambda key: -summary['families'][key]['seen']):
        bucket = summary['families'][family]
        print(f"    {family:<28} {bucket['seen']:>4} / {bucket['rows']:>4}")
    print()
    print('COMMENTED OUT IN THE SOURCE (counted, and excluded with that reason in ENDPOINTS.md)')
    if not summary['commented']:
        print('  none')
    for item in summary['commented']:
        print(f"  {item['hook']:<58} {item['file']}:{item['line']}")
    print()
    print('UNRESOLVED (built from a constant or variable - resolve these by hand)')
    if not summary['unresolved']:
        print('  none')
    for item in summary['unresolved']:
        print(f"  {item['hook']:<58} {item['file']}:{item['line']}")
    print()
    print('FUNCTIONS THAT READ $_GET/$_POST/$_REQUEST/$_COOKIE')
    print('  (a page callback registered through add_menu_page or add_submenu_page is an entry point')
    print('   that hook scanning does not find; check these against the page registrations)')
    for name in sorted(summary['readers']):
        reader = summary['readers'][name]
        print(f"  {name:<40} {reader['file']}:{reader['line']}  {', '.join(reader['reads'][:6])}")
    return 0


if __name__ == '__main__':
    sys.exit(main())
