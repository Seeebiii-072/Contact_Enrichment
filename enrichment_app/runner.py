import contextlib
import io
import logging


logger = logging.getLogger(__name__)


def run_enrichment(input_file, output_file):
    stdout = io.StringIO()
    stderr = io.StringIO()

    try:
        from linkedin_finder import main as run_linkedin_finder

        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            run_linkedin_finder(
                input_file=str(input_file),
                output_file=str(output_file),
            )

        return {
            "success": True,
            "stdout": stdout.getvalue()[-12000:],
            "stderr": stderr.getvalue()[-5000:],
        }
    except Exception as exc:
        logger.exception("Enrichment failed")
        return {
            "success": False,
            "stdout": stdout.getvalue()[-12000:],
            "stderr": (stderr.getvalue() + f"\n{exc}")[-5000:],
        }
