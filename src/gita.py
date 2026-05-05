#!/usr/bin/env python3
"""
Srimad Bhagavad Gita CLI
A command-line interface to fetch and read verses from the Srimad Bhagavad Gita.
Data source: https://github.com/anurag-chand/DharmicData
"""

import sys
import argparse
import requests
import json
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

BASE_URL = "https://raw.githubusercontent.com/anurag-chand/DharmicData/main/SrimadBhagvadGita/"

def fetch_chapter_data(chapter_num):
    """Fetches JSON data for a specific chapter from the remote repository."""
    url = f"{BASE_URL}bhagavad_gita_chapter_{chapter_num}.json"
    try:
        response = requests.get(url)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error: Unable to fetch data for chapter {chapter_num}. Please check your internet connection.")
        print(f"Details: {e}")
        sys.exit(1)

def find_verse(data, verse_num):
    """Searches for a specific verse number in the chapter data."""
    verses = data.get("BhagavadGitaChapter", [])
    for verse in verses:
        if verse.get("verse") == verse_num:
            return verse
    return None

def generate_summary(verse_text, translation, commentary):
    """Generates a summary using NVIDIA NIM LLM."""
    api_key = os.getenv("NIM_API_KEY")
    base_url = os.getenv("NIM_BASE_URL", "https://integrate.api.nvidia.com/v1")
    model = os.getenv("NIM_MODEL", "meta/llama-3.1-8b-instruct")

    if not api_key:
        print("\nError: NIM_API_KEY not found. Please set it in your .env file to use the --summary feature.")
        return None

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    prompt = (
        f"Provide a concise summary and spiritual essence of the following Bhagavad Gita verse.\n\n"
        f"Verse (Sanskrit): {verse_text}\n"
        f"Translation: {translation}\n"
        f"Commentary: {commentary}\n\n"
        f"Summary:"
    )

    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": "You are a spiritual guide and expert on the Bhagavad Gita. Provide concise, profound summaries."},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.5,
        "max_tokens": 512
    }

    try:
        response = requests.post(f"{base_url}/chat/completions", headers=headers, json=payload)
        response.raise_for_status()
        result = response.json()
        return result['choices'][0]['message']['content'].strip()
    except Exception as e:
        return f"Error generating summary: {e}"

def main():
    parser = argparse.ArgumentParser(
        prog="gita",
        description="📖 Srimad Bhagavad Gita CLI - Access sacred verses, translations, and commentaries.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python gita.py 4.2                     # Fetch Chapter 4, Verse 2 (Default author)
  python gita.py 2.47 --author sivananda  # Fetch Verse 2.47 with Swami Sivananda's translation
  python gita.py 1.1 --list-authors      # See all available translators and commentators
  python gita.py 2.47 --summary          # Generate AI summary for the verse
        """
    )

    parser.add_argument(
        "verse_id",
        metavar="CHAPTER.VERSE",
        help="Specify the chapter and verse to fetch (e.g., 4.2 for Chapter 4, Verse 2)."
    )

    parser.add_argument(
        "-a", "--author",
        metavar="NAME",
        default="swami ramsukhdas",
        help="Filter translation and commentary by author name (e.g., 'ramsukhdas', 'sivananda', 'shankaracharya').\n"
             "Case-insensitive partial matching is supported. (Default: 'swami ramsukhdas')"
    )

    parser.add_argument(
        "-l", "--list-authors",
        action="store_true",
        help="Display all available translators and commentators for the requested verse."
    )

    parser.add_argument(
        "-s", "--summary",
        action="store_true",
        help="Generate an AI summary of the verse using NVIDIA NIM LLM."
    )

    if len(sys.argv) == 1:
        parser.print_help(sys.stderr)
        sys.exit(1)

    args = parser.parse_args()

    # Parse chapter and verse
    try:
        if "." not in args.verse_id:
            raise ValueError
        chapter_str, verse_str = args.verse_id.split(".")
        chapter_num = int(chapter_str)
        verse_num = int(verse_str)
    except ValueError:
        print(f"Error: '{args.verse_id}' is not a valid format. Please use CHAPTER.VERSE (e.g., 4.2).")
        sys.exit(1)

    if not (1 <= chapter_num <= 18):
        print(f"Error: Chapter {chapter_num} does not exist. The Gita has chapters 1 to 18.")
        sys.exit(1)

    # Fetch and find verse
    data = fetch_chapter_data(chapter_num)
    verse_data = find_verse(data, verse_num)

    if not verse_data:
        print(f"Error: Verse {verse_num} was not found in Chapter {chapter_num}.")
        sys.exit(1)

    # Handle author listing
    if args.list_authors:
        print(f"\n--- Authors for Gita {chapter_num}.{verse_num} ---")
        print("\nTranslators:")
        for t in sorted(verse_data.get("translations", {}).keys()):
            print(f"  - {t}")
        print("\nCommentators:")
        for c in sorted(verse_data.get("commentaries", {}).keys()):
            print(f"  - {c}")
        print("\nUse --author <name> to select one.")
        return

    # Output formatting
    border = "=" * 60
    sub_border = "-" * 60

    print(f"\n{border}")
    print(f" SRIMAD BHAGAVAD GITA - CHAPTER {chapter_num}, VERSE {verse_num} ".center(60))
    print(f"{border}")

    # Devanagari
    print("\n[ Devanagari Verse ]")
    print(verse_data.get("text", "N/A").strip())

    # Translation
    author_query = args.author.lower()
    translations = verse_data.get("translations", {})
    trans_author = next((k for k in translations if author_query in k.lower()), None)
    
    print(f"\n[ Translation - {trans_author if trans_author else 'Not Found'} ]")
    if trans_author:
        print(translations[trans_author].strip())
    else:
        print(f"No translation found matching '{args.author}'. Use --list-authors to see available options.")

    # Commentary
    commentaries = verse_data.get("commentaries", {})
    comm_author = next((k for k in commentaries if author_query in k.lower()), None)

    commentary_text = commentaries[comm_author].strip() if comm_author else "No commentary found."
    print(f"\n[ Commentary - {comm_author if comm_author else 'Not Found'} ]")
    print(commentary_text)

    # Summary
    if args.summary:
        print("\n[ AI Summary ]")
        print("Generating summary...")
        summary = generate_summary(
            verse_data.get("text", "").strip(),
            translations[trans_author].strip() if trans_author else "No translation found.",
            commentary_text
        )
        if summary:
            print(summary)

    print(f"\n{border}\n")

if __name__ == "__main__":
    main()
