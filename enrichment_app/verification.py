import logging
import re
from urllib.parse import urlparse


logger = logging.getLogger(__name__)


def normalize_text(text):
    if not text:
        return ""

    text = str(text).lower().strip()
    text = re.sub(r"[^a-z0-9\s-]", " ", text)
    text = text.replace("-", " ")
    text = re.sub(r"\s+", " ", text).strip()

    return text


def verify_linkedin_name(name, linkedin_url):
    if not name or not linkedin_url:
        return False

    try:
        name = str(name).strip()
        linkedin_url = str(linkedin_url).strip()

        url_match = re.search(
            r'https?://(?:[\w-]+\.)?linkedin\.com/in/[^)\s"\],]+',
            linkedin_url,
            re.IGNORECASE
        )

        if not url_match:
            logger.info("Invalid LinkedIn URL: %s", linkedin_url)
            return False

        actual_url = url_match.group(0).strip()
        actual_url = actual_url.split("?")[0]
        actual_url = actual_url.split("#")[0]
        actual_url = actual_url.rstrip(".,;:)]}")

        parsed = urlparse(actual_url)
        path = parsed.path.strip("/")
        parts = path.split("/")

        if len(parts) < 2:
            return False

        if parts[0].lower() != "in":
            return False

        profile_slug = parts[1].lower()
        profile_slug = re.sub(r"-\d+$", "", profile_slug)
        profile_name = re.sub(r"[-_.]+", " ", profile_slug)
        profile_name = re.sub(r"\d+", " ", profile_name)
        profile_name = re.sub(r"\s+", " ", profile_name).strip()

        input_name = normalize_text(name)
        input_name = re.sub(r"\s+", " ", input_name).strip()
        profile_name = re.sub(r"\s+", " ", profile_name).strip()

        logger.info(
            "Name verification: input=%s profile=%s url=%s",
            input_name,
            profile_name,
            actual_url,
        )

        input_tokens = input_name.split()
        profile_tokens = profile_name.split()
        profile_set = set(profile_tokens)

        if input_name == profile_name:
            logger.info("EXACT MATCH: %s -> %s", name, actual_url)
            return True

        if len(input_tokens) >= 2 and len(profile_tokens) >= 2:
            input_first = input_tokens[0]
            input_last = input_tokens[-1]
            profile_first = profile_tokens[0]
            profile_last = profile_tokens[-1]

            if input_first == profile_first and input_last == profile_last:
                logger.info("FIRST/LAST MATCH: %s -> %s", name, actual_url)
                return True

        if len(input_tokens) >= 2:
            input_first = input_tokens[0]
            input_last = input_tokens[-1]

            if input_first in profile_set and input_last in profile_set:
                logger.info("FIRST/LAST TOKEN MATCH: %s -> %s", name, actual_url)
                return True

        if len(input_tokens) >= 2:
            important_tokens = {input_tokens[0], input_tokens[-1]}

            if important_tokens.issubset(profile_set):
                logger.info("IMPORTANT NAME TOKENS MATCH: %s -> %s", name, actual_url)
                return True

        compact_input = re.sub(r"[^a-z0-9]", "", input_name.lower())
        compact_profile = re.sub(r"[^a-z0-9]", "", profile_name.lower())

        if compact_input and compact_input in compact_profile:
            logger.info("NAME CONTAINED IN PROFILE: %s -> %s", name, actual_url)
            return True

        logger.info("MISMATCH: %s -> %s", name, actual_url)
        return False

    except Exception:
        logger.exception("LinkedIn verification error")
        return False
