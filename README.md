# EODH index workflows

Spectral index workflows for the EO DataHub Workflow Runner. Each product rebuilds one of EOPro's products as a Hub workflow: it runs on one STAC item, over a drawn area of interest or the whole scene, and writes a Cloud Optimised GeoTIFF (COG) with STAC that the Hub's map viewer can render.

All products share one Docker image and one version. Each product has its own CWL file and its own workflow catalogue record.

The repository started from the `eodh-workflow-starter` template. [AGENTS.md](AGENTS.md) describes the template's rules, checks and release steps, which still apply.

## Products

| Workflow ID | What it calculates | Collections | CWL | Record |
|---|---|---|---|---|
| `eodh-ndvi` | NDVI, `(nir - red) / (nir + red)`, the same values as EOPro. Shown with `ylgn` from -0.2 to 1. | `sentinel-2-c1-l2a`, `sentinel2_ard` | [cwl/eodh-ndvi.cwl](cwl/eodh-ndvi.cwl) | [records/eodh-ndvi.json](records/eodh-ndvi.json) |
| `eodh-evi` | EVI, `2.5 * (nir - red) / (nir + 6 * red - 7.5 * blue + 1)`, the same values as EOPro. Shown with `ylgn` from -1 to 1. | `sentinel-2-c1-l2a`, `sentinel2_ard` | [cwl/eodh-evi.cwl](cwl/eodh-evi.cwl) | [records/eodh-evi.json](records/eodh-evi.json) |
| `eodh-savi` | SAVI as EOPro computes it, `(nir - red) / ((nir + red + 0.5) * 1.5)`. Shown with `ylgn` from -1 to 1. | `sentinel-2-c1-l2a`, `sentinel2_ard` | [cwl/eodh-savi.cwl](cwl/eodh-savi.cwl) | [records/eodh-savi.json](records/eodh-savi.json) |
| `eodh-nbr` | NBR, `(nir - swir22) / (nir + swir22)`, the same values as EOPro, on the 10 m `nir` grid. Shown with `rdylgn` from -1 to 1. | `sentinel-2-c1-l2a`, `sentinel2_ard` | [cwl/eodh-nbr.cwl](cwl/eodh-nbr.cwl) | [records/eodh-nbr.json](records/eodh-nbr.json) |
| `eodh-ndwi` | NDWI, `(green - nir) / (green + nir)`, the same values as EOPro. High values are water. Shown with `rdbu` from -1 to 1, so water is blue. | `sentinel-2-c1-l2a`, `sentinel2_ard` | [cwl/eodh-ndwi.cwl](cwl/eodh-ndwi.cwl) | [records/eodh-ndwi.json](records/eodh-ndwi.json) |
| `eodh-dnbr` | dNBR, `NBR(baseline) - NBR(item)`, on the 10 m `nir` grid of the input item, and the seven USGS burn-severity classes from it (Key & Benson, 2006). dNBR is shown with `rdylgn_r` from -1 to 1, the classes with the USGS colours. Takes a `baseline` input too. | `sentinel-2-c1-l2a`, `sentinel2_ard` | [cwl/eodh-dnbr.cwl](cwl/eodh-dnbr.cwl) | [records/eodh-dnbr.json](records/eodh-dnbr.json) |

Every product takes these two inputs:

- `stac_item`: the URL of the STAC item, as a string.
- `aoi`: the area of interest, a GeoJSON Polygon, MultiPolygon, or a Feature with one of those, as a string. Pixels outside it are NaN.

`aoi` is optional for the single-index products (`eodh-ndvi`, `eodh-ndwi`, `eodh-evi`, `eodh-savi` and `eodh-nbr`). Without it, or with an empty or blank string, the output covers the whole scene, on the grid of the product's first band. Pixels are NaN only where an input band has no data, where reflectance is <= 0, or where the result is not finite. `eodh-dnbr` requires `aoi`, because its baseline search needs an area that both images cover.

`eodh-dnbr` takes a third input:

- `baseline`: a date range, as `start/end` (dates or datetimes, for example `2023-05-01/2023-05-31`), that ends before the input item's date. The input item is the image after the fire. The workflow finds the image before the fire itself: it searches the input item's own collection, through the item's own catalogue, for items inside the date range on the same tile whose footprint covers the area of interest. It picks the item with the least cloud (`eo:cloud_cover`); ties go to the date closest to the input item. It fails if no item matches. The output item names the baseline item it used (`eodh:baseline_item_id`, `eodh:baseline_item_href`), and links to both items with `derived_from`. Positive dNBR is burnt.

The workflows fetch their own data, so ADES runs no stage-in step for them. A workflow fetches the item JSON from the URL, then reads only the area of interest, or the whole band with no area, from each band it needs, with HTTP range requests. It reads `http://`, `https://` and `file://` hrefs, without credentials. Relative hrefs are resolved against the item URL. Any other href, such as `s3://`, fails with a message that names it.

The CWL passes the product name to the image as the fixed argument `--workflow=<workflow ID>`. Users and the catalogue never see it.

## Repository layout

| Path | Contents |
|---|---|
| `src/workflow.py` | The dispatcher. It finds the products in `src/products/` and runs the one named by `--workflow`. |
| `src/products/` | One module per product. Each sets `NAME` (the workflow ID) and `run()`. |
| `src/common/` | Code the products share: AOI handling, band lookup, the brightness rule, and `run_index_product`, which makes a single-index product. |
| `src/main.py` | The entrypoint that the CWL calls. Do not edit it. |
| `src/eodh_workflow/` | Helpers from the template. Do not edit them. |
| `cwl/<workflow ID>.cwl` | The workflow definition that the Hub runs, one per product |
| `cwl/<workflow ID>.job.json` | The fixture that `make check-docker` runs the CWL on |
| `examples/<workflow ID>.<item>.execute.json` | Request bodies to run a deployed workflow on the Hub (`POST .../processes/<workflow ID>/execution`) |
| `records/<workflow ID>.json` | The product's `workflow-catalogue` record |
| `scripts/make_golden.py` | Writes the EOPro golden arrays in `tests/fixtures/golden/`. Run by hand in an `eodh-workflows` environment. |
| `tests/` | Tests, including the EOPro parity tests |

## Checks

Prerequisites: [uv](https://docs.astral.sh/uv/), and Docker with `buildx` for `make check-docker`.

```bash
make install       # dependencies and pre-commit hooks
make check         # lint, tests, cwltool --validate on every CWL, versions
make check-docker  # build the image and run every CWL on its fixture through cwltool (needs the network)
make run           # run one product without Docker: make run WORKFLOW=eodh-ndvi
```

`make help` lists every command.

## How to add a product

Adding a product needs no change to shared code: no edit to `src/workflow.py`, the `Makefile` or `scripts/`. It needs no stage-in either: the product gets its bands through `band()`, which reads them from the fetched item.

1. **Product module.** Add `src/products/<name>.py` with `NAME = "eodh-<name>"` and `run(inputs, output_dir) -> OutputSpec`. For a single-index product, `run()` only calls `run_index_product` from `common`, as `src/products/ndvi.py` does. It passes:
   - `name`: the workflow ID, `NAME`;
   - `index`: the short index name, used for the item ID suffix, the band name and the render key;
   - `bands`: the STAC common names of the input bands, for example `("red", "nir")`. The output is on the grid of the first band, so put the finest band first. A band on another grid in the same CRS is read onto it by nearest neighbour; a band in another CRS fails;
   - `formula`: a function that takes each band's reflectance as a keyword argument named by its common name, for example `def ndvi(red, nir)`;
   - `title`, `description`, `keywords`, and `render`: the render's `rescale` and `colormap_name`.

   `run_index_product` does the rest: it reads the item with `item_input`, scales each band to reflectance with `brightness()`, sets reflectance <= 0 to nodata, writes the AOI COG and returns the `OutputSpec`. A product that is not a single index writes its own `run()` with the other parts of `src/common/`: the AOI, the bands (`band()`) and the brightness rule. Set the `CollectionSpec` id to the workflow ID.
2. **CWL.** Copy `cwl/eodh-ndvi.cwl` to `cwl/eodh-<name>.cwl`. Change the `Workflow` `id`, `label` and `doc`, and the tool's `arguments` to `["--workflow=eodh-<name>"]`. Keep the image and version.
3. **Fixture.** Add `cwl/eodh-<name>.job.json` with the item URL and AOI that `make check-docker` runs it on.
4. **Record.** Copy `records/eodh-ndvi.json` to `records/eodh-<name>.json`. Change the `id`, title, description, keywords, `applicableCollections` and the `application` link.
5. **Tests.** Add tests for the product's values, and parity tests against EOPro golden arrays where EOPro has the product.
6. Run `make check` and `make check-docker`, and add the product to the table above.

## Versions and release

One version covers the image and every product. It is in `pyproject.toml`, and in `s:softwareVersion` and the `dockerPull` tag of every CWL in `cwl/`.

- `make versions` shows the version in each place.
- `make bump VERSION=x.y.z` sets it everywhere.

Release by pushing a `vX.Y.Z` tag; see [AGENTS.md](AGENTS.md#7-release). The image is `ghcr.io/eo-datahub/eodh-index-workflows`.

## Helpers version

The helpers' version is in `src/eodh_workflow/__init__.py`, and changes are in [CHANGELOG.md](CHANGELOG.md).
