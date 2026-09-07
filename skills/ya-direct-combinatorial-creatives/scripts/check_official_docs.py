#!/usr/bin/env python3
"""Check availability of the Yandex-owned documentation used by the skill."""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

URLS = (
    "https://www.yandex.ru/support/direct/ru/unified-performance-campaign/create-comb-ad",
    "https://www.yandex.ru/support/direct/ru/efficiency/images",
    "https://yandex.ru/support/direct/ru/product-gallery/goods",
    "https://yandex.ru/support/direct/ru/products-mobile-apps-ads/recommendations",
    "https://yandex.ru/dev/direct/doc/ru/update-tga",
    "https://yandex.ru/dev/direct/doc/ru/objects/adimage",
    "https://yandex.ru/support/direct-commander-new/ru/ads/adimages",
    "https://www.yandex.ru/support/direct/ru/moderation/ad-rules",
    "https://b2b.yandex.ru/adv/edu/materials/kak-podbirat-kartinki-dlya-reklamy-v-direct",
)


def check(url: str, timeout: float) -> dict[str, object]:
    request = Request(url, headers={"User-Agent": "ya-direct-combinatorial-creatives/1.0 docs-check"})
    try:
        with urlopen(request, timeout=timeout) as response:
            return {"url": url, "ok": 200 <= response.status < 400, "status": response.status, "final_url": response.geturl()}
    except HTTPError as exc:
        return {"url": url, "ok": False, "status": exc.code, "error": str(exc)}
    except (URLError, TimeoutError, OSError) as exc:
        return {"url": url, "ok": False, "status": None, "error": str(exc)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--timeout", type=float, default=20)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    with ThreadPoolExecutor(max_workers=4) as executor:
        results = list(executor.map(lambda url: check(url, args.timeout), URLS))
    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        for result in results:
            status = result.get("status") or "ERR"
            print(f"{'OK' if result['ok'] else 'FAIL'} {status} {result['url']}")
        print(f"{sum(bool(item['ok']) for item in results)}/{len(results)} available")
    return 0 if all(item["ok"] for item in results) else 1


if __name__ == "__main__":
    sys.exit(main())
