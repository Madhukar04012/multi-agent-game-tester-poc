import datetime
import os


def now_iso():
    return datetime.datetime.utcnow().replace(microsecond=0).isoformat() + "Z"


def save_dom_snapshot(page, selector, out_dir, filename_prefix="dom"):
    os.makedirs(out_dir, exist_ok=True)
    try:
        element = page.query_selector(selector)
        if element:
            html = element.inner_html()
        else:
            html = page.content()
    except Exception:
        html = ""
    path = os.path.join(out_dir, f"{filename_prefix}.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    return path
