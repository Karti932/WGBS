import os
import sys
import subprocess
import glob

#  Add project root to Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.utils import load_config, setup_logging, check_tool


def run_alignment():
    config = load_config()

    output_base = config["output_dir"]
    trimmed_dir = os.path.join(output_base, "trimmed")
    align_dir = os.path.join(output_base, "02_alignment")
    genome_folder = config["genome_folder"]
    threads = config.get("threads", 4)

    os.makedirs(align_dir, exist_ok=True)

    logger = setup_logging(os.path.join(align_dir, "alignment.log"))

    # Check tools
    bismark = check_tool("bismark", config)
    samtools = check_tool("samtools", config)

    # Detect paired-end trimmed FASTQs
    r1_files = sorted(glob.glob(os.path.join(trimmed_dir, "*_1_val_1.fq.gz")))
    r2_files = sorted(glob.glob(os.path.join(trimmed_dir, "*_2_val_2.fq.gz")))

    if not r1_files or not r2_files:
        logger.error("Trimmed paired-end FASTQ files not found. Run QC step first.")
        return

    if len(r1_files) != len(r2_files):
        logger.error("Mismatch between trimmed R1 and R2 files.")
        return

    logger.info(f"Found {len(r1_files)} samples for alignment")

    for r1, r2 in zip(r1_files, r2_files):
        sample = os.path.basename(r1).replace("_1_val_1.fq.gz", "")
        logger.info(f"Aligning sample: {sample}")

        sorted_bam = os.path.join(align_dir, f"{sample}.sorted.bam")

        # Skip if already aligned
        if os.path.exists(sorted_bam):
            logger.info(f"Alignment already exists for {sample}, skipping")
            continue

        # Run Bismark
        logger.info("Running Bismark alignment")
        subprocess.run(
            [
                bismark,
                "--genome", genome_folder,
                "-1", r1,
                "-2", r2,
                "--parallel", str(threads),
                "-o", align_dir
            ],
            check=True
        )

        # Find Bismark BAM output
        bam_file = os.path.join(
            align_dir, f"{sample}_bismark_bt2_pe.bam"
        )

        if not os.path.exists(bam_file):
            logger.error(f"Bismark BAM not found for {sample}")
            continue

        # Sort BAM
        logger.info("Sorting BAM")
        subprocess.run(
            [
                samtools,
                "sort",
                "-@", str(threads),
                "-o", sorted_bam,
                bam_file
            ],
            check=True
        )

        # Index BAM
        logger.info("Indexing BAM")
        subprocess.run(
            [samtools, "index", sorted_bam],
            check=True
        )

        # Cleanup unsorted BAM to save disk
        os.remove(bam_file)

    logger.info("Alignment step completed successfully")

if __name__ == "__main__":
    run_alignment()
