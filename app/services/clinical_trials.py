import httpx
import time

from app.logger import logger


# ClinicalTrials.gov API v2 endpoint
API_URL = "https://clinicaltrials.gov/api/v2/studies"

# Maximum number of retries
MAX_RETRIES = 3

# Request timeout
TIMEOUT = 30.0


def fetch_trials(
    condition="Rheumatoid Arthritis",
    page_size=5,
    page_token=None
):
    """
    Fetch Phase 2 clinical trials from ClinicalTrials.gov.

    Features:
    - Automatic retries
    - Timeout handling
    - Error handling
    - Pagination
    - Logging
    """

    params = {
        "query.cond": condition,
        "filter.advanced": "AREA[Phase]PHASE2",
        "pageSize": page_size,
        "format": "json",
        "countTotal": "true"
    }

    # Add pagination token
    if page_token:
        params["pageToken"] = page_token

    for attempt in range(MAX_RETRIES + 1):

        try:

            logger.info(
                f"Fetching trials for condition: {condition}"
            )

            response = httpx.get(
                API_URL,
                params=params,
                timeout=TIMEOUT
            )

            # Retry temporary server errors and rate limits
            if response.status_code == 429 or response.status_code >= 500:

                if attempt < MAX_RETRIES:

                    delay = 2 ** attempt

                    logger.warning(
                        f"API returned {response.status_code}. "
                        f"Retrying in {delay} seconds..."
                    )

                    time.sleep(delay)
                    continue

            response.raise_for_status()

            data = response.json()

            logger.info(
                f"Successfully fetched "
                f"{len(data.get('studies', []))} trials"
            )

            return data

        except httpx.TimeoutException:

            logger.warning(
                f"Request timed out. Attempt {attempt + 1}"
            )

        except httpx.HTTPStatusError as error:

            logger.error(
                f"HTTP error: {error}"
            )

            return None

        except httpx.RequestError as error:

            logger.warning(
                f"Connection error: {error}"
            )

        except ValueError:

            logger.error(
                "Invalid JSON response received"
            )

            return None

        # Retry temporary connection or timeout failures
        if attempt < MAX_RETRIES:

            delay = 2 ** attempt

            logger.info(
                f"Retrying request in {delay} seconds"
            )

            time.sleep(delay)

    logger.error(
        "Maximum retry attempts exceeded. API request failed."
    )

    return None
