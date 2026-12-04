# Fix missing ANYmal-D CSV header when resuming into a new log directory

## Problem

When ANYmal-D training resumes from `last.pt` into a fresh output directory, the logger opens `train_log.csv` in append mode and skips the header because the run is resuming. A reader such as `csv.DictReader` then consumes the first metrics row as column names.

## Change

Write the header when a resumed log is empty. Appending to a populated log keeps its existing header. Fresh-run behavior is preserved.

The [standalone branch](https://github.com/qwwwfs/terrain-grounded-imagination/tree/fix-anymal-resume-csv-header) is based on upstream `ac75a3233f4fcdffb9d677be9d7284fb801a7619`. It changes one line in `tgi_anymal/src/tgi_anymal/training/logger.py`.

## Verification

Using PyTorch on CPU and temporary directories, reproduced the first-row parsing failure with the upstream logger. Verified that the patch makes the first row readable when resuming into a new directory, avoids repeating the header when resuming into a populated log, and preserves the header in a fresh run. The check exercises the logger without launching Isaac Lab or training.
