import logging
import shutil

from fastapi import FastAPI, File, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .config import AppConfig
from .logging_config import configure_logging
from .results import load_results
from .runner import run_enrichment


logger = logging.getLogger(__name__)


def create_app(config: AppConfig | None = None) -> FastAPI:
    configure_logging()
    config = config or AppConfig()
    config.upload_dir.mkdir(exist_ok=True)

    app = FastAPI(title="LinkedIn Contact Enrichment")
    app.mount("/static", StaticFiles(directory=config.frontend_dir), name="static")

    @app.get("/")
    def home():
        return FileResponse(config.frontend_dir / "index.html")

    @app.post("/upload")
    async def upload_file(file: UploadFile = File(...)):
        try:
            with config.upload_input_path.open("wb") as buffer:
                shutil.copyfileobj(file.file, buffer)

            shutil.copy2(config.upload_input_path, config.root_input_path)
            logger.info("Uploaded %s to %s", file.filename, config.root_input_path)

            return {"success": True, "filename": file.filename}
        except Exception as exc:
            logger.exception("Upload failed")
            return {"success": False, "error": str(exc)}

    @app.post("/start")
    def start_enrichment():
        return run_enrichment(
            input_file=config.root_input_path,
            output_file=config.output_path,
        )

    @app.get("/download")
    def download_output():
        if not config.output_path.exists():
            return {"error": f"{config.output_path.name} not found"}

        return FileResponse(
            config.output_path,
            media_type="text/csv",
            filename=config.output_path.name
        )

    @app.get("/results")
    def get_results():
        return load_results(config.output_path)

    return app
