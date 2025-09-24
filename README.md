# Google Play Review Exporter

A configurable Python script to scrape reviews for multiple Android apps across various languages from the Google Play Store and save them to CSV files.

## Features

-   **Multi-App Scraping**: Fetches reviews for a list of app IDs defined in a config file.
-   **Multi-Language Support**: Scrapes reviews in all unique languages derived from a country-language map.
-   **Configuration Driven**: Easily manage app IDs and language settings via an external `config.json` file.
-   **Robust Data Processing**: Handles deduplication, sorts reviews by date, and formats data for analysis.
-   **Clean CSV Output**: Exports structured data into a separate CSV file for each app.
-   **Command-Line Interface**: Flexible execution with command-line arguments for config and output paths.

## Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Timmatt-Lee/google-play-review-exporter.git
cd google-play-review-exporter
```

### 2. Create a Virtual Environment (Recommended)

It's a best practice to use a virtual environment to manage project dependencies.

```bash
# For Windows
python -m venv venv
.\venv\Scripts\activate

# For macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

Install the required Python packages using pip.

```bash
pip install -r requirements.txt
```

## Configuration

Modify the `config.json` file to specify which apps to scrape:

-   `app_ids`: A list of Google Play Store application IDs. To find an app's ID, check its URL: `https://play.google.com/store/apps/details?id=com.example.app`. The ID is `com.example.app`.
-   `country_to_lang_map`: A mapping of country codes to their primary language(s). The script uses this to efficiently scrape reviews across different languages.

**Example `config.json`:**

```json
{
  "app_ids": [
    "com.google.android.gm",
    "com.facebook.katana"
  ],
  "country_to_lang_map": {
    "US": "en",
    "JP": "ja",
    "DE": "de"
  }
}
```

## Usage

Run the script from your terminal. The output CSV files will be saved in the `output/` directory by default.

```bash
python main.py
```

### Command-Line Arguments

-   `--config`: Specify a custom path to your configuration file.
    ```bash
    python main.py --config /path/to/your/custom_config.json
    ```
-   `--output`: Specify a custom directory for the output CSV files.
    ```bash
    python main.py --output ./my_reviews
    ```

## Output

The script generates one CSV file per app ID in the specified output directory (e.g., `output/com.google.android.gm_reviews.csv`).

The CSV file contains the following columns:

-   `timestamp`: The date and time the review was submitted.
-   `user_name`: The name of the user who left the review.
-   `review_content`: The full text of the review.
-   `rating`: The star rating (1-5).
-   `thumbs_up_count`: The number of users who found the review helpful.
-   `lang`: The language code for which the review was scraped.
-   `country`: The country code used for the scraping request.

## License

This project is licensed under the MIT License. See the `LICENSE` file for details.
