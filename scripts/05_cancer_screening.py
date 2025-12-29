import os
import glob
import pandas as pd
import numpy as np

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.utils import load_config, setup_logging, check_tool


def stream_bismark_cov(file_path, max_rows=1_000_000):
    """
    Stream Bismark coverage file safely (memory-safe).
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

def screen_markers(df, markers):
    """
    Apply simple methylation-based cancer screening rules.
    """
    results = {}

    # Global methylation proxy
    global_meth = df['beta'].mean()
    results['Global_Methylation'] = round(global_meth, 4)

    for marker in markers:
        name = marker['name']
        chr_ = marker['chr']
        start = marker['start']
        end = marker['end']
        mtype = marker['type']
        cancer = marker.get('cancer_type', 'Unknown')

        region_df = df[
            (df['chr'] == chr_) &
            (df['start'] >= start) &
            (df['start'] <= end)
        ]

        if region_df.empty:
            results[name] = np.nan
            results[f"{name}_Status"] = "No Data"
            continue

        avg_beta = region_df['beta'].mean()
        results[name] = round(avg_beta, 4)

        status = "Normal"
        if mtype == "hypermethylation" and avg_beta > 0.6:
            status = f"High Risk ({cancer})"
        elif mtype == "hypomethylation" and avg_beta < 0.4:
            status = f"High Risk ({cancer})"

        results[f"{name}_Status"] = status

    return results

def run_cancer_screening():
    config = load_config()

    output_base = config['output_dir']
    meth_dir = os.path.join(output_base, '03_methylation')
    cancer_dir = os.path.join(output_base, '05_cancer')

    os.makedirs(cancer_dir, exist_ok=True)

    logger = setup_logging(os.path.join(cancer_dir, 'screening.log'))

    markers = config.get('cancer_markers', [])
    cov_files = glob.glob(os.path.join(meth_dir, "*.bismark.cov.gz"))

    if not cov_files:
        logger.error("No methylation coverage files found. Run extraction step first.")
        return

    if not markers:
        logger.error("No cancer markers defined in config.yaml")
        return

    all_results = []

    for cov in cov_files:
        sample = os.path.basename(cov).replace(".bismark.cov.gz", "")
        logger.info(f"Running cancer screening for sample: {sample}")

        try:
            df = stream_bismark_cov(cov)
            res = screen_markers(df, markers)
            res["Sample"] = sample
            all_results.append(res)
        except Exception as e:
            logger.error(f"Screening failed for {sample}: {e}")

    if all_results:
        out_file = os.path.join(cancer_dir, "screening_report.csv")
        df_out = pd.DataFrame(all_results)
        cols = ["Sample"] + [c for c in df_out.columns if c != "Sample"]
        df_out = df_out[cols]
        df_out.to_csv(out_file, index=False)
        logger.info(f"Cancer screening report written to {out_file}")

if __name__ == "__main__":
    run_cancer_screening()
