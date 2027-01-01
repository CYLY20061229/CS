#!/usr/bin/env python3
"""把本次对话中由 LLM 设计的语义化域值扩展为 JSON 字典。"""

import json
from pathlib import Path


def numbered(prefix, count=80):
    return [f"{prefix}{index:03d}" for index in range(1, count + 1)]


domains = {
    "商品编号": numbered("SKU"),
    "品牌": [f"跨境品牌{index:02d}" for index in range(1, 81)],
    "原产国": [f"原产国{index:02d}" for index in range(1, 81)],
    "关税税率": [f"{index / 10:.1f}%" for index in range(1, 81)],
    "仓库编号": numbered("WH"),
    "仓库名称": [f"海外仓{index:02d}" for index in range(1, 81)],
    "库存数量": [str(index * 5) for index in range(1, 81)],
    "订单编号": numbered("ORD"),
    "买家编号": numbered("BUY"),
    "收货国家": [f"收货国{index:02d}" for index in range(1, 81)],
    "承运商": [f"国际承运商{index:02d}" for index in range(1, 81)],
}

Path(__file__).with_name("llm_domains.json").write_text(
    json.dumps(domains, ensure_ascii=False, indent=2), encoding="utf-8"
)
