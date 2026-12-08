"""Data acquisition tools that sit beside the main GEE pipeline (gee_data_collection.py).

real_cloud_export  real Sentinel-2 cloud/shadow masks and cloudy/clear pairs for the train and val AOIs
                   (never test), read by evaluation/real_cloud_eval.py. See docs/real_clouds.md.

Nothing here imports ``ee`` or ``geemap`` at import time, so planners and tests run without GEE.
"""
