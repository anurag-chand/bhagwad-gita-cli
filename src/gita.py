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

    print(f"\n[ Commentary - {comm_author if comm_author else 'Not Found'} ]")
    if comm_author:
        print(commentaries[comm_author].strip())
    else:
        print(f"No commentary found matching '{args.author}'. Use --list-authors to see available options.")

    print(f"\n{border}\n")

if __name__ == "__main__":
    main()
