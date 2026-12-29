Scene source for the renders in `../assets`. Needs Python 3.13 and `pip install bpy opencv-python-headless pillow numpy`.

    python scr.py                       # screen, blueprint and page textures
    python shots.py still 1 airlock     # one room: colour, depth and alarm passes (airlock reward lab desk records manual)
    python shots.py surface 1           # also: plan 1
    python shots.py asset 0 32 gold silver usdt
    python shots.py film 1 0            # 181 vault frames; safe to stop and resume
    python seq.py surface_out airlock_in reward_out lab_in lab_out desk_in desk_out records_in records_out manual_in
    python mid.py surface_out reward_out ...   # in-between frames where the camera moves fast (motion.json)
    python post.py stills               # grade and pack into ../assets
    python mov.py 0 1 2 3 4 5           # encode the clips into ../assets/film (needs ffmpeg)

Share pack: `stickers.py`, `posters.py`, `pages.py`, `loops.py` and `broadcast.py` draw the social graphics with the mascot kit in `pack.py`.

Film posters: `poster3d.py <plates> 1296 40 closed ajar inside wheel gold silver usdt trio`, then `film_posters.py <plates> <out>`.
