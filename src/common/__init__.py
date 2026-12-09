"""Code shared by the products: the input item, the AOI, the band reader, the brightness rule and the
single-index product."""

from .aoi import parse_aoi, parse_optional_aoi, write_aoi_cog
from .bands import band, brightness
from .baseline import find_baseline_item
from .fetch import fetch_item, item_input
from .index import reflectance, run_index_product

__all__ = [
    "band",
    "brightness",
    "fetch_item",
    "find_baseline_item",
    "item_input",
    "parse_aoi",
    "parse_optional_aoi",
    "reflectance",
    "run_index_product",
    "write_aoi_cog",
]
