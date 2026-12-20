
import requests
from bs4 import BeautifulSoup


def read_job_advert(url: str) -> str:
    """
    Reads the text content of a public job advert URL.
    """

    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    try:
        response = requests.get(
            url,
            headers=headers,
            timeout=20
        )

        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        # Remove unnecessary page elements
        for element in soup([
            "script",
            "style",
            "nav",
            "footer",
            "header"
        ]):
            element.decompose()

        # Extract visible text
        text = soup.get_text(separator=" ", strip=True)

        if not text:
            raise ValueError("No readable text found on the page.")

        return text

    except requests.exceptions.RequestException as error:
        raise RuntimeError(
            f"Could not access the job advert: {error}"
        ) from error
