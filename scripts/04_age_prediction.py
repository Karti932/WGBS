import os
import sys
import subprocess
import glob

#  Add project root to Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.utils import load_config, setup_logging, check_tool


def stream_bismark_cov(file_path, max_rows=1_000_000):
    """
    Stream Bismark coverage file safely.
    Reads only first N rows to avoid memory crash.
    """
    cols = ['chr', 'start', 'end', 'meth_percent', 'count_meth', 'count_unmeth']
    df = pd.read_csv(
        file_path,
        sep='\t',
        header=None,
        names=cols,
        nrows=max_rows
    )
    df['beta'] = df['meth_percent'] / 100.0
    return df

def dummy_age_clock(df):
    """
    Dummy biological age estimator.
    Placeholder for Horvath/Hannum/Biolearn.
    """
    avg_meth = df['beta'].mean()
    return 20 + (50 * avg_meth)

def run_age_prediction():
    config = load_config()

    age_dir = os.path.join(config['output_dir'], '04_age')
    meth_dir = os.path.join(config['output_dir'], '03_methylation')

    os.makedirs(age_dir, exist_ok=True)

    logger = setup_logging(os.path.join(age_dir, 'age.log'))

    cov_files = glob.glob(os.path.join(meth_dir, "*.bismark.cov.gz"))

    if not cov_files:
        logger.error("No methylation coverage files found. Run extraction step first.")
        return

    results = []

    for cov in cov_files:
        sample = os.path.basename(cov).replace(".bismark.cov.gz", "")
        logger.info(f"Estimating age for sample: {sample}")

        try:
            df = stream_bismark_cov(cov)
            age = dummy_age_clock(df)

            results.append({
                "Sample": sample,
                "Predicted_Biological_Age": round(age, 2)
            })

            logger.info(f"{sample}: Predicted Age = {age:.2f}")

        except Exception as e:
            logger.error(f"Age prediction failed for {sample}: {e}")

    if results:
        out_file = os.path.join(age_dir, "predicted_ages.csv")
        pd.DataFrame(results).to_csv(out_file, index=False)
        logger.info(f"Age prediction results written to {out_file}")

if __name__ == "__main__":
    run_age_prediction()
