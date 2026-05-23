"""
Chapter 50, Listing 50.9 - The production checkpoint rotation.

Extracted from the chapter generator script.
Deploy / run inside a Databricks workspace; outside Databricks the
_runtime shim provides local fallbacks so this file still imports.
"""

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses

# Reuses save_checkpoint defined in Listing 50.8.
from listing_50_08_complete_checkpoint_save_resume import save_checkpoint


# The production checkpoint rotation. Keep the last three checkpoints
# in a UC Volume; write atomically; name by step.
import os

CHECKPOINT_DIR = "/Volumes/main_prod/retail/checkpoints/fine_tune_2026_04_24"
KEEP = 3

def rotate_checkpoints(dir_path: str, keep: int = 3):
    ckpts = sorted([f for f in os.listdir(dir_path)
                    if f.startswith("ckpt_step_")])
    while len(ckpts) > keep:
        os.remove(os.path.join(dir_path, ckpts.pop(0)))

def checkpoint_every_n(model, optimizer, scheduler, step, N=500):
    if step % N != 0:
        return
    tmp_path  = f"{CHECKPOINT_DIR}/ckpt_step_{step}.tmp"
    final_path = f"{CHECKPOINT_DIR}/ckpt_step_{step}.pt"
    save_checkpoint(model, optimizer, scheduler, epoch=0, step=step, path=tmp_path)
    os.rename(tmp_path, final_path)        # atomic rename; never see half-written
    rotate_checkpoints(CHECKPOINT_DIR, keep=KEEP)
