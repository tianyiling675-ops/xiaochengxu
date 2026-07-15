from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "location_catalog.json"
MINIAPP_TS = ROOT / "apps" / "wechat-miniapp" / "data" / "location_catalog.ts"


def main() -> None:
    catalog = json.loads(SOURCE.read_text(encoding="utf-8"))
    rendered = json.dumps(catalog, ensure_ascii=False, indent=2)
    MINIAPP_TS.write_text(
        "import type { LocationCatalog } from '../types/chart';\n\n"
        f"const catalog: LocationCatalog = {rendered};\n\n"
        "export default catalog;\n",
        encoding="utf-8",
    )
    print(f"synced {len(catalog.get('items', []))} cities to miniapp catalog")


if __name__ == "__main__":
    main()
