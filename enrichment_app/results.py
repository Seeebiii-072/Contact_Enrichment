import logging
from pathlib import Path

import pandas as pd

from .verification import verify_linkedin_name


logger = logging.getLogger(__name__)


def load_results(output: Path) -> dict:
    if not output.exists():
        return {"success": True, "count": 0, "data": []}

    encodings = ["utf-8-sig", "utf-8", "cp1252", "latin1"]
    last_error = None

    for encoding in encodings:
        try:
            logger.info("Reading %s with encoding: %s", output.name, encoding)

            df = pd.read_csv(
                output,
                encoding=encoding,
                dtype=str,
                keep_default_na=False
            )
            df = df.fillna("")

            if "Flag" not in df.columns:
                df["Flag"] = "NO"

            if "Flag Reason" not in df.columns:
                df["Flag Reason"] = ""

            for index, row in df.iterrows():
                name = str(row.get("Name", "")).strip()
                linkedin_url = str(row.get("LinkedIn URL", "")).strip()

                logger.info("Checking record %s", index + 1)
                logger.info("Name: %s", name)
                logger.info("LinkedIn: %s", linkedin_url)

                if linkedin_url and name:
                    is_match = verify_linkedin_name(name, linkedin_url)

                    if is_match:
                        df.at[index, "Flag"] = "NO"
                        df.at[index, "Flag Reason"] = ""
                        logger.info("VERIFIED: %s", name)
                    else:
                        df.at[index, "Flag"] = "YES"
                        df.at[index, "Flag Reason"] = "mismatching profile"
                        logger.info("FLAGGED: %s", name)
                else:
                    if not str(df.at[index, "Flag"]).strip():
                        df.at[index, "Flag"] = "NO"

                    if not str(df.at[index, "Flag Reason"]).strip():
                        df.at[index, "Flag Reason"] = ""

            df.to_csv(output, index=False, encoding="utf-8-sig")

            data = df.to_dict(orient="records")
            logger.info("Successfully loaded %s records", len(data))

            return {"success": True, "count": len(data), "data": data}

        except UnicodeDecodeError as e:
            logger.warning("Encoding %s failed: %s", encoding, e)
            last_error = str(e)
            continue

        except Exception as e:
            logger.exception("CSV read error with %s", encoding)
            last_error = str(e)
            continue

    return {
        "success": False,
        "error": f"Could not decode {output.name}. Last error: {last_error}",
        "count": 0,
        "data": []
    }
