# main.py

import pandas as pd
from google_play_scraper import reviews_all, Sort
import time
import random
import json
import logging
import argparse
from pathlib import Path

# --- 1. Setup robust logging ---
# Using logging is more professional than print() for tracking script execution.
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)


def load_config(config_path: Path) -> dict:
    """Loads configuration from a JSON file."""
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        logging.error(
            f"Configuration file not found at '{config_path}'. Please create it.")
        exit(1)
    except json.JSONDecodeError:
        logging.error(
            f"Invalid JSON format in '{config_path}'. Please check the syntax.")
        exit(1)


def get_unique_languages(lang_map: dict) -> list[str]:
    """Extracts unique language codes from the country-to-language map."""
    unique_languages = set()
    for lang in lang_map.values():
        if isinstance(lang, list):
            unique_languages.update(lang)
        else:
            unique_languages.add(lang)
    return sorted(list(unique_languages))


def get_country_for_lang(lang_code: str, lang_map: dict) -> str:
    """Finds a representative country code for a given language code."""
    if lang_code == 'en':
        return 'US'  # 'US' usually has the most comprehensive 'en' reviews
    for country, lang in lang_map.items():
        if (isinstance(lang, list) and lang_code in lang) or (lang == lang_code):
            return country
    return 'US'  # Fallback to 'US' if no specific country is found


def scrape_reviews_for_app(app_id: str, languages: list[str], lang_map: dict) -> list[dict]:
    """Scrapes reviews for a single app across all specified languages."""
    all_reviews = []
    logging.info(f">>>>>> Starting process for app: {app_id} <<<<<<")

    for i, lang_code in enumerate(languages):
        country_code = get_country_for_lang(lang_code, lang_map)
        logging.info(
            f"--- ({i+1}/{len(languages)}) Scraping for language: '{lang_code}' (using country: '{country_code}') ---")

        # Use a small, random delay to be polite to the server
        time.sleep(random.uniform(0.5, 1.5))

        try:
            result = reviews_all(
                app_id,
                lang=lang_code,
                country=country_code,
                sort=Sort.NEWEST,
                filter_score_with=None
            )

            if not result:
                logging.warning(
                    f"  -> No reviews found for language '{lang_code}'.")
                continue

            # Add language and country metadata to each review for better analysis
            for review in result:
                review['lang'] = lang_code
                review['country'] = country_code

            all_reviews.extend(result)
            logging.info(
                f"  -> Successfully fetched {len(result)} reviews for '{lang_code}'.")

        except Exception as e:
            logging.error(
                f"  -> An error occurred while scraping for '{lang_code}': {e}", exc_info=False)

    logging.info(
        f">>>>>> Finished scraping for {app_id}. Total raw reviews collected: {len(all_reviews)} <<<<<<")
    return all_reviews


def process_and_save_reviews(reviews: list[dict], app_id: str, output_dir: Path):
    """Processes the collected reviews and saves them to a CSV file."""
    if not reviews:
        logging.warning(
            f"No reviews were collected for {app_id}. Skipping file generation.")
        return

    df = pd.DataFrame(reviews)

    # Deduplicate based on reviewId
    original_count = len(df)
    df.drop_duplicates(subset=['reviewId'], inplace=True)
    dedup_count = len(df)
    if original_count > dedup_count:
        logging.info(
            f"Removed {original_count - dedup_count} duplicate reviews. {dedup_count} unique reviews remain.")

    # Define final columns
    columns_to_keep = ['at', 'userName', 'content',
                       'score', 'thumbsUpCount', 'lang', 'country']

    # Ensure all columns exist, adding them as empty if not
    for col in columns_to_keep:
        if col not in df.columns:
            df[col] = None

    df_slim = df[columns_to_keep].copy()

    # Convert to datetime and sort
    df_slim['at'] = pd.to_datetime(df_slim['at'])
    df_slim = df_slim.sort_values(by='at', ascending=False)

    # Rename columns to be more descriptive
    df_slim = df_slim.rename(columns={
        'at': 'timestamp',
        'userName': 'user_name',
        'content': 'review_content',
        'score': 'rating',
        'thumbsUpCount': 'thumbs_up_count'
    })

    # Save to CSV
    output_dir.mkdir(parents=True, exist_ok=True)
    output_file = output_dir / f'{app_id}_reviews.csv'
    df_slim.to_csv(output_file, index=False, encoding='utf-8-sig')
    logging.info(
        f"Successfully processed and saved reviews to '{output_file}'")


def main():
    """Main function to orchestrate the scraping and processing."""
    parser = argparse.ArgumentParser(
        description="Google Play Store Review Scraper")
    parser.add_argument(
        '--config',
        type=Path,
        default=Path('config.json'),
        help='Path to the configuration JSON file.'
    )
    parser.add_argument(
        '--output',
        type=Path,
        default=Path('output'),
        help='Directory to save the output CSV files.'
    )
    args = parser.parse_args()

    config = load_config(args.config)
    app_ids = config.get('app_ids', [])
    lang_map = config.get('country_to_lang_map', {})

    if not app_ids:
        logging.error("No 'app_ids' found in the config file. Exiting.")
        return

    unique_languages = get_unique_languages(lang_map)
    logging.info(
        f"Starting scraper for {len(app_ids)} app(s) across {len(unique_languages)} language(s).")

    for app_id in app_ids:
        reviews = scrape_reviews_for_app(app_id, unique_languages, lang_map)
        process_and_save_reviews(reviews, app_id, args.output)
        print("-" * 70)  # Visual separator

    logging.info("All apps have been processed. Script finished.")


if __name__ == "__main__":
    main()
