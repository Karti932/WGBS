import os
import sys
import subprocess
import glob

# 🔥 Add project root to Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.utils import load_config, setup_logging, check_tool


def run_qc():
    config = load_config()

    input_dir = config["input_dir"]
    output_base = config["output_dir"]
    threads = config.get("threads", 4)

    qc_dir = os.path.join(output_base, "01_qc")
    trimmed_dir = os.path.join(output_base, "trimmed")

    os.makedirs(qc_dir, exist_ok=True)
    os.makedirs(trimmed_dir, exist_ok=True)

    logger = setup_logging(os.path.join(qc_dir, "qc.log"))

    # Check tools
    trim_galore = check_tool("trim_galore", config)
    fastqc = check_tool("fastqc", config)

    # Detect paired-end FASTQ files
    r1_files = sorted(glob.glob(os.path.join(input_dir, "*_1.fastq.gz")))
    r2_files = sorted(glob.glob(os.path.join(input_dir, "*_2.fastq.gz")))

    if not r1_files or not r2_files:
        logger.error("Paired-end FASTQ files not found (_1.fastq.gz / _2.fastq.gz)")
        return

    if len(r1_files) != len(r2_files):
        logger.error("Mismatch between R1 and R2 FASTQ files")
        return

    logger.info(f"Found {len(r1_files)} paired-end samples")

    for r1, r2 in zip(r1_files, r2_files):
        sample_name = os.path.basename(r1).replace("_1.fastq.gz", "")
        logger.info(f"Processing sample: {sample_name}")

        # Step 1: FastQC on raw reads
        logger.info("Running FastQC on raw reads")
        subprocess.run(
            [
                fastqc,
                "-t", str(threads),
                "-o", qc_dir,
                r1, r2
            ],
            check=True
        )

        # Step 2: Trim Galore (paired-end)
        logger.info("Running Trim Galore")
        subprocess.run(
            [
                trim_galore,
                "--paired",
                "--cores", str(threads),
                "--output_dir", trimmed_dir,
                r1, r2
            ],
            check=True
        )

    logger.info("QC & Trimming completed successfully")

if __name__ == "__main__":
    run_qc()
