import os
import sys
import subprocess
import glob

#  Add project root to Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.utils import load_config, setup_logging, check_tool


def run_extraction():
    config = load_config()

    output_base = config["output_dir"]
    align_dir = os.path.join(output_base, "02_alignment")
    meth_dir = os.path.join(output_base, "03_methylation")
    threads = config.get("threads", 4)

    os.makedirs(meth_dir, exist_ok=True)

    logger = setup_logging(os.path.join(meth_dir, "extraction.log"))

    extractor = check_tool("bismark_methylation_extractor", config)

    # ONLY use sorted BAM files
    bam_files = glob.glob(os.path.join(align_dir, "*.sorted.bam"))

    if not bam_files:
        logger.error("No sorted BAM files found. Run alignment step first.")
        return

    logger.info(f"Found {len(bam_files)} BAM files for methylation extraction")

    for bam in bam_files:
        sample = os.path.basename(bam).replace(".sorted.bam", "")
        logger.info(f"Extracting methylation for sample: {sample}")

        # Skip if extraction already exists
        cpg_report = os.path.join(meth_dir, f"{sample}.bismark.cov.gz")
        if os.path.exists(cpg_report):
            logger.info(f"Methylation already extracted for {sample}, skipping")
            continue

        cmd = [
            extractor,
            "--paired-end",
            "--bedGraph",
            "--counts",
            "--gzip",
            "--multicore", str(threads),
            "-o", meth_dir,
            bam
        ]

        try:
            subprocess.run(cmd, check=True)
        except subprocess.CalledProcessError as e:
            logger.error(f"Methylation extraction failed for {sample}: {e}")
            continue

    logger.info("Methylation extraction completed successfully")

if __name__ == "__main__":
    run_extraction()
