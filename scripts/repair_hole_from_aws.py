"""Repair missing Level III data via Unidata AWS Bucket.

Runs from cron for the previous hour.
"""

import os
from datetime import datetime

import boto3
import click
from botocore import UNSIGNED
from botocore.config import Config

s3 = boto3.client("s3", config=Config(signature_version=UNSIGNED))


@click.command()
@click.option(
    "--valid", type=click.DateTime(), help="Hour to Run", required=True
)
def main(valid: datetime):
    """Go Main Go."""
    os.chdir("/mnt/nexrad3/nexrad/NIDS")
    for nexrad in os.listdir("."):
        if not os.path.isdir(nexrad):
            continue
        os.chdir(nexrad)
        for prod in os.listdir("."):
            if not os.path.isdir(prod):
                continue
            os.chdir(prod)
            response = s3.list_objects_v2(
                Bucket="unidata-nexrad-level3",
                Prefix=f"{nexrad}_{prod}_{valid:%Y_%m_%d_%H}",
            )
            for obj in response.get("Contents", []):
                # HGX_N0Q_2022_03_22_12_01_25
                remote_fn = obj["Key"]
                ts = datetime.strptime(
                    remote_fn, f"{nexrad}_{prod}_%Y_%m_%d_%H_%M_%S"
                )
                local_fn = f"{prod}_{ts:%Y%m%d}_{ts:%H%M}"
                if not os.path.isfile(local_fn):
                    print(f"{remote_fn} -> {local_fn}")
                    s3.download_file(
                        "unidata-nexrad-level3", remote_fn, local_fn
                    )
            os.chdir("..")
        os.chdir("..")


if __name__ == "__main__":
    main()
