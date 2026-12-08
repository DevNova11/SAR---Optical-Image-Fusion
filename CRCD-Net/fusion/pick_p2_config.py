"""Pick the P2 U-Net config to seed, using the SELECTION slice only (never val).

    python -I fusion/pick_p2_config.py logs/p2_unet_full_s0.json logs/p2_unet_d2_s0.json ...

Prints the winning run name (highest selection-slice PSNR, SSIM as tie-break).
Only SAR+optical configs should be passed: the single-modality runs are ablations, not candidates.
"""
import json
import sys


def score(path):
    with open(path) as f:
        r = json.load(f)
    m = r["select"]["trained_crcdnet"]
    return m["psnr"], m["ssim"], r["name"]


if __name__ == "__main__":
    rows = sorted((score(p) for p in sys.argv[1:]), reverse=True)
    for psnr, ssim, name in rows:
        print(f"# {name}: select PSNR {psnr:.3f} SSIM {ssim:.4f}", file=sys.stderr)
    print(rows[0][2])
