# Changelog

Changes to the helpers in `src/eodh_workflow/` and to the template around them. Each version is a template tag.
To upgrade a workflow, replace `src/eodh_workflow/` and `tests/helpers/` with the ones from the new tag, then make
the changes listed here.

From 0.5.0 the file also lists workflow releases of `eodh-index-workflows`. A workflow release says when the helpers
do not change.

## 0.6.0

Workflow release of `eodh-index-workflows`. The helpers in `src/eodh_workflow/` do not change.

- `sentinel2_ard` bands are read as surface reflectance: the raw values (reflectance x 1000) are multiplied by
  0.001. Before, they were used as they are, as EOPro does. That made the constants in EVI (`+ 1`) and SAVI
  (`+ 0.5`) too small to matter, so ARD EVI was mostly above 1, up to the hundreds, and ARD SAVI was about twice
  the L2A value. ARD and L2A EVI and SAVI now agree for the same scene. NDVI, NDWI, NBR and dNBR are ratios, so
  their values do not change.
- `eodh-savi` uses the textbook SAVI, `1.5 * (nir - red) / (nir + red + 0.5)`. It used EOPro's
  `(nir - red) / ((nir + red + 0.5) * 1.5)`, which divides by 1.5 where it should multiply, so values were 2.25
  times too small.
- EOPro parity tests now cover only the cases where EOPro is right: NBR and NDWI on both collections, and EVI on
  L2A. A new test checks that ARD and L2A give similar NDVI, EVI and SAVI for the same scene.

## 0.5.1

Workflow release of `eodh-index-workflows`. The helpers in `src/eodh_workflow/` do not change.

- An `aoi` of `NULL` means no area. ADES sends `NULL` for an optional input that the user left out, so in 0.5.0 a
  Hub run without an area failed with `The aoi parameter is not GeoJSON. Received: NULL`.

## 0.5.0

Workflow release of `eodh-index-workflows`. The helpers in `src/eodh_workflow/` do not change.

- `aoi` is optional for `eodh-ndvi`, `eodh-ndwi`, `eodh-evi`, `eodh-savi` and `eodh-nbr`. With no area, or a blank
  one, the output covers the whole scene. The CWL types `aoi` as `string?`, and the records set `"required": false`.
- With no area, the output item's footprint is the input item's geometry, not the edges of the tile grid.
- A run with an area gives the same output as 0.4.1.
- `eodh-dnbr` still requires `aoi`. Only its version changes.
- Each single-index product has an `examples/eodh-<name>.l2a.no-aoi.execute.json` example with `stac_item` only.
- The image retries a failed HTTP range request 8 times (`GDAL_HTTP_MAX_RETRY`), not 5. A whole scene makes many more
  requests than an area of interest.

## 0.1.0

First release. The helpers come from `eodh-raster-workflows` 2.0.2.

- `write_outputs`: declarative STAC output, with a collection ID that is unique to each run and renders on the
  collection and on each item.
- `read_staged_item`, `StacItemInput.band()`: read the item that ADES stage-in wrote.
- `write_cog`, `write_cog_chunked`: COG output, in memory or in chunks sized to the container's memory limit.
- `fallback_render`, `remap_source_renders`: renders for outputs that have no fixed render.
- `output_problems`, `python -m eodh_workflow validate`: offline validation of an output directory.
- `stage_item`, `python -m eodh_workflow stage`: a stage-in directory with synthetic rasters for a real item.
