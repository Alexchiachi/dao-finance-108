#!/usr/bin/env python3
"""部署前檢查 _site/：只有已解鎖的講次，沒有原稿或工具。有問題就讓部署失敗。"""
import re
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_public import OUT, today_utc8  # noqa: E402
from schedule import release_date  # noqa: E402

today = today_utc8()
date.fromisoformat(today)
files = [p.relative_to(OUT).as_posix() for p in OUT.rglob("*") if p.is_file()]
bad = [f for f in files if f.startswith(("articles", "tools/", ".github/")) or f.endswith((".md", ".py"))]
seen = set()
for f in files:
    m = re.match(r"(?:a/(\d{3})/|content/(\d{3})\.json|images/(\d{3})_cover)", f)
    if m:
        n = int(next(g for g in m.groups() if g))
        seen.add(n)
        if release_date(n) > today:
            bad.append(f)
want = {n for n in range(1, 109) if release_date(n) <= today}
missing = sorted(n for n in want if not (OUT / f"a/{n:03d}/index.html").exists())
if bad or missing:
    print("不該發布：", bad[:20], "缺頁：", missing)
    sys.exit(1)
print(f"[check_public] {today}：{len(want)} 講，檢查通過")
