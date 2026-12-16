import os, re, sys
from collections import Counter
PATTERNS = [
    ("fb_var",     re.compile(r"""['"]fallback_cb['"]\s*=>\s*(?!['"])""")),
    ("walker_var", re.compile(r"""['"]walker['"]\s*=>\s*(?!['"])""")),
    ("cuf_atts",   re.compile(r"call_user_func(?:_array)?\s*\(\s*\$atts\b")),
    ("cuf_super",  re.compile(r"call_user_func(?:_array)?\s*\(\s*\$_?(?:GET|POST|REQUEST)")),
    ("usort_atts", re.compile(r"\busort\s*\([^;]{0,140},\s*\$atts\s*\[")),
    ("map_atts",   re.compile(r"\barray_(?:map|filter|walk)\s*\(\s*\$atts\s*\[")),
    ("hook_atts",  re.compile(r"\badd_(?:filter|action)\s*\(\s*\$atts\s*\[")),
    ("literal_fb", re.compile(r"""['"]fallback_cb['"]\s*=>\s*sanitize_text_field""")),
]
GUARD = re.compile(r"is_callable|function_exists|method_exists|in_array\s*\(|class_exists")
rows, read, php = [], 0, 0
root = sys.argv[1]
for slug in sorted(os.listdir(root)):
    base = os.path.join(root, slug)
    if not os.path.isdir(base): continue
    read += 1
    for dirpath, _d, files in os.walk(base):
        for fn in files:
            if not fn.endswith(".php"): continue
            p = os.path.join(dirpath, fn)
            try:
                if os.path.getsize(p) > 3_000_000: continue
                text = open(p, encoding="utf-8", errors="replace").read()
            except OSError: continue
            php += 1
            lines = text.splitlines()
            for pid, rx in PATTERNS:
                for m in rx.finditer(text):
                    i = text.count("\n", 0, m.start())
                    win = "\n".join(lines[max(0, i-25): i+26])
                    rows.append((slug, os.path.relpath(p, base), i+1, pid,
                                 "yes" if GUARD.search(win) else "no",
                                 " ".join(lines[i].strip().split())[:150]))
print(f"plugins {read}; php {php}; hits {len(rows)}; {Counter(r[3] for r in rows).most_common()}")
open("hits3.tsv","w").write("slug\tfile\tline\tpattern\tguarded\tsnippet\n" + "\n".join("\t".join(map(str,r)) for r in rows) + "\n")
