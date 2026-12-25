# PubMed Literature Review

Batch keyword search for PubMed. Runs a list of search terms and exports all matching papers to a single Excel file, with each paper tagged by the keyword that found it.

## Features

- Searches any number of keywords in one run
- Records which keyword returned which paper
- Exports full reference, journal, authors, year, PMID, DOI and link
- Filters by publication year
- Uses the official NCBI E-utilities API, no web scraping

## Installation

Requires Python 3.

```bash
pip install requests pandas openpyxl
```

## Usage

Edit the settings at the top of `pubmed-lit-review.py`:

```python
EMAIL = "your.email@example.com"

OUT_DIR = "output"

KEYWORDS = [
    "first search term",
    "second search term",
]
```

Run the script:

```bash
python pubmed-lit-review.py
```

Results are saved in the `OUT_DIR` folder as `ICE_element_NCBI_download.xlsx`. Close this file in Excel before running the script again.

## Configuration

| Setting | Default | Description |
|---|---|---|
| `EMAIL` | set before running | Contact email requested by NCBI |
| `OUT_DIR` | set before running | Output folder, created if missing |
| `KEYWORDS` | example terms | Search terms, each searched separately |
| `YEAR_MIN` | `2020` | Earliest publication year (`None` for all years) |
| `MAX_PER_KEYWORD` | `30` | Maximum papers per keyword |
| `NCBI_API_KEY` | empty | Optional [NCBI API key](https://www.ncbi.nlm.nih.gov/account/settings/) for faster searches |

## Output

| Column | Description |
|---|---|
| `Keyword` | Search term that returned the paper |
| `Reference` | Authors, year, title, journal |
| `Journal` | Journal name |
| `Author(s)` | First three authors, then et al. |
| `Year` | Publication year |
| `Link` | DOI link, or PubMed page if no DOI is available |
| `PMID` | PubMed ID |
| `DOI` | Digital Object Identifier |

## Notes

- Papers matching more than one keyword appear once per keyword.
- Only papers indexed in PubMed are included.
- PDFs are not downloaded.

## Author

Sarobi Das
