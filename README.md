# PubMed Literature Review

Batch keyword search for PubMed. Runs a list of search terms and exports all matching papers to a single Excel file, with each paper tagged by the keyword that found it.

## Features

- Searches any number of keywords in one run
- Records which keyword returned which paper
- Exports full reference, journal, authors, year, PMID, DOI and link
- Filters by publication year
- Uses the official NCBI E-utilities API, no web scraping

## Requirements

- Python 3
- requests
- pandas
- openpyxl

## Installation

```bash
pip install -r requirements.txt
```

## Usage

Edit the settings at the top of `pubmed_lit_review.py`:

```python
EMAIL = "your.email@example.com"

KEYWORDS = [
    "first search term",
    "second search term",
]
```

Run the script:

```bash
python pubmed_lit_review.py
```

Results are saved to `output/pubmed_results.xlsx`. Close this file in Excel before running the script again.

## Configuration

| Setting | Default | Description |
|---|---|---|
| `EMAIL` | none | Contact email requested by NCBI |
| `KEYWORDS` | example terms | Search terms, each searched separately |
| `YEAR_MIN` | `2020` | Earliest publication year (`None` for all years) |
| `MAX_PER_KEYWORD` | `30` | Maximum papers per keyword |
| `OUT_DIR` | `output` | Output folder |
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
