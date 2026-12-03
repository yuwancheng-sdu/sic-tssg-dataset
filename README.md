# SiC Solution Growth Dataset — Code

Code, documentation and a runnable example for the Data Descriptor:

> **Text-mined dataset of silicon carbide solution growth with defect outcomes using a large language model**
> *Scientific Data* (under review)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24774396.svg)](https://doi.org/10.5281/zenodo.24774396)

---

## What is here vs. on Zenodo

- **This repository** contains the **code** (extraction, normalization, validation and
  figure scripts), the human-authored **coding manual**, the **field dictionary**
  (`docs/schema.md`), and the **double-coding / field-validation records**
  (`validation/kappa_fulltext*.json`, `validation/beta_result.json`,
  `validation/field_result_*.json`).
- **The dataset itself is archived on Zenodo** under a CC BY 4.0 licence and should be
  cited via its DOI. The Zenodo deposit contains exactly four files:

  | File (on Zenodo) | Description |
  |---|---|
  | `cases.csv` | The dataset: 754 cases × 55 fields |
  | `index_master.csv` | Registry of 468 screened papers (307 contribute cases), incl. `first_author` and `journal` |
  | `raw_extraction_records.csv` | Raw structured extraction records (before cleaning/de-duplication) |
  | `README.md` | Data description + full field dictionary (55 fields) |

  If the code and the data ever diverge, the Zenodo version is authoritative.

## Repository layout

```
sic-growth-dataset/
├── README.md
├── LICENSE                  # MIT (code)
├── CITATION.cff
├── requirements.txt
├── coding_manual.md         # human-authored coding manual
├── docs/
│   └── schema.md            # field dictionary (55 fields)
├── validation/              # double-coding / field-validation records (55 fields)
├── scripts/                 # extraction, normalization, validation, figures
└── examples/
    └── quickstart.py
```

## Quick start

1. Download `cases.csv` from the Zenodo record and place it in this repository root
   (or pass its path via the `CASES_CSV` environment variable / first command-line
   argument).
2. Install dependencies and run the example:

```bash
python -m pip install -r requirements.txt
python examples/quickstart.py
```

`quickstart.py` loads the dataset, filters experimental growth rates, reproduces the
solvent medians of Table 4, and prints the negative-data statistics.

## Reproducing the dataset

The released `cases.csv` is regenerated from the Zenodo `raw_extraction_records.csv`.
Download the Zenodo deposit, place `raw_extraction_records.csv` at the repository root,
then split it back into `raw2/` and run the deterministic, idempotent pipeline:

```bash
python scripts/raw_csv_to_raw2.py  # raw_extraction_records.csv -> data/raw2/*.json
python scripts/merge2.py          # raw2/*.json -> cases.csv
python scripts/clean_cases.py   # -> 778 non-empty rows
python scripts/data_fixes.py    # general dedup, simulation flags, solvent normalization
python scripts/dedup_by_doi.py  # merge duplicate DOI registrations
python scripts/join_meta.py     # attach DOI-derived metadata
```

The five steps reproduce the released file at row level (identical `case_id` set). The
released CSV additionally contains `solvent_full`, the `improved` defect relabel, and
manually completed bibliographic metadata, applied after the five steps and documented
in the manuscript.

### Verification

```bash
python scripts/verify_all_numbers.py   # recompute the paper's statistics
python scripts/preupload_audit.py      # data ↔ paper ↔ schema audit
```

## Reproducibility notes

- **Extraction model.** Structured extraction used **DeepSeek-V4-Pro** under the
  instructions in `coding_manual.md`.
- **Blind re-coding.** The second coder's blind records are kept in `validation/` for provenance; the released `cases.csv` carries only the primary coding, and `merge2.py` skips the re-coding columns by design.
- **Units.** Temperatures in °C; growth rates in **µm/h**.
- **ΔT.** Retained as reported; the sign convention is not normalized.

## Citation

If you use this dataset, please cite the Data Descriptor and the Zenodo archive:

```bibtex
@article{sic_growth_dataset_2026,
  author  = {Zhang, Xiying and Yu, Wancheng and Zhao, Dongsheng and Wang, Jianfei and Chen, Yiyang},
  title   = {Text-mined dataset of silicon carbide solution growth with defect
             outcomes using a large language model},
  journal = {Scientific Data},
  year    = {2026},
  doi     = {10.5281/zenodo.24774396}
}
```

See [`CITATION.cff`](CITATION.cff) for the machine-readable version.

## License

- **Code** (`scripts/`, `examples/`): MIT — see [`LICENSE`](LICENSE).
- **Data** (on Zenodo): CC BY 4.0.

Source PDFs are **not** redistributed; only the extracted data and short verbatim
evidence snippets (necessary for verification) are included in the Zenodo deposit.
