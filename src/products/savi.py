"""SAVI, (1 + L) * (NIR - Red) / (NIR + Red + L) with L = 0.5 (Huete, 1988), with EOPro's nodata rules."""

from pathlib import Path

import numpy as np

from common import run_index_product
from eodh_workflow import OutputSpec, WorkflowInputs

NAME = "eodh-savi"

# Soil brightness factor. EOPro (xarray-spatial 0.4.0) divides by (1 + L) instead of multiplying by
# it, which makes SAVI 2.25 times too small. This module uses the textbook formula.
L = 0.5


def savi(nir: np.ndarray, red: np.ndarray) -> np.ndarray:
    with np.errstate(divide="ignore", invalid="ignore"):
        return (1 + L) * (nir - red) / (nir + red + L)


def run(inputs: WorkflowInputs, output_dir: Path) -> OutputSpec:
    return run_index_product(
        inputs,
        output_dir,
        name=NAME,
        index="savi",
        bands=("nir", "red"),
        formula=savi,
        title="SAVI",
        description=(
            "Soil Adjusted Vegetation Index, 1.5 * (NIR - Red) / (NIR + Red + 0.5), from Sentinel-2 "
            "surface reflectance over the area of interest."
        ),
        keywords=["savi", "vegetation", "sentinel-2"],
        render={"rescale": [[-1, 1]], "colormap_name": "ylgn"},
    )
