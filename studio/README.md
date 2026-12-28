Scene source for the renders in `../assets`. Needs Python 3.13 and `pip install bpy opencv-python-headless pillow numpy`.

    python scr.py                       # screen, blueprint and page textures
    python shots.py still 1 airlock     # one room: colour, depth and alarm passes (airlock reward lab desk records manual)
    python shots.py surface 1           # also: plan 1, blast 1
    python shots.py asset 0 32 gold silver usdt
    python shots.py film 1 0            # 181 vault frames; safe to stop and resume
    python post.py stills film          # grade, pack and encode into ../assets (needs ffmpeg)
