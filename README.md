# Srimad Bhagavad Gita CLI

A Python-based command-line interface to fetch and read verses from the Srimad Bhagavad Gita. The data is fetched in real-time from the [DharmicData](https://github.com/anurag-chand/DharmicData) repository.

## Features

- Fetch any verse using `CHAPTER.VERSE` format (e.g., `4.2`).
- View verse in original **Devanagari** script.
- Support for multiple **Translators** and **Commentators**.
- Case-insensitive partial matching for author names.
- List available authors for any specific verse.
- **AI Summary**: Generate a concise summary and spiritual essence of any verse using NVIDIA NIM LLMs.

## Installation

1. **Clone or download** this repository.
2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Setup Environment Variables**:
   Copy `.env.example` to `.env` and add your NVIDIA NIM API Key.
   ```bash
   cp .env.example .env
   ```

## Usage

Run the script using Python:

```bash
python src/gita.py <CHAPTER.VERSE> [OPTIONS]
```

### Examples

- **Fetch Chapter 4, Verse 2** (using default author Swami Ramsukhdas):
  ```bash
  python src/gita.py 4.2
  ```

- **Fetch Verse 2.47 with a specific author** (e.g., Sivananda):
  ```bash
  python src/gita.py 2.47 --author sivananda
  ```

- **List all available authors** for a verse:
  ```bash
  python src/gita.py 1.1 --list-authors
  ```

- **Generate an AI summary** for a verse:
  ```bash
  python src/gita.py 2.47 --summary
  ```

### Options

- `CHAPTER.VERSE`: The chapter and verse number (e.g., `18.78`).
- `-a, --author NAME`: Filter translation and commentary by author name. Supports partial matching.
- `-l, --list-authors`: List all available translators and commentators for the verse.
- `-s, --summary`: Generate an AI summary using NVIDIA NIM LLM.
- `-h, --help`: Show the help message and exit.

## Data Source
This CLI uses data from the [anurag-chand/DharmicData](https://github.com/anurag-chand/DharmicData) repository, which curates texts from sources like IIT Kanpur Gita Supersite.
