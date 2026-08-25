import os
from dataclasses import dataclass
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class AppConfig:
    base_dir: Path = BASE_DIR
    frontend_dir: Path = BASE_DIR / "frontend"
    upload_dir: Path = BASE_DIR / "uploads"
    input_filename: str = os.getenv("ENRICHMENT_INPUT_FILE", "SPS-BMS1.xlsx")
    output_filename: str = os.getenv("ENRICHMENT_OUTPUT_FILE", "output.csv")

    @property
    def root_input_path(self) -> Path:
        return self.base_dir / self.input_filename

    @property
    def upload_input_path(self) -> Path:
        return self.upload_dir / self.input_filename

    @property
    def output_path(self) -> Path:
        return self.base_dir / self.output_filename
