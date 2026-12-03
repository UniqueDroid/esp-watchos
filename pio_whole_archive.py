import glob
import json
import os
from functools import reduce

Import("env")


def link_fragments(build_dir):
    pattern = os.path.join(build_dir, ".cmake", "api", "v1", "reply", "target-*.elf-*.json")
    paths = glob.glob(pattern)
    if not paths:
        return []
    with open(paths[0]) as f:
        return [frag["fragment"] for frag in json.load(f).get("link", {}).get("commandFragments", [])]


def whole_archives(fragments):
    def step(acc, frag):
        inside, found = acc
        if frag == "-Wl,--whole-archive":
            return True, found
        if frag == "-Wl,--no-whole-archive":
            return False, found
        return inside, (found + [frag] if inside else found)

    return reduce(step, fragments, (False, []))[1]


build_dir = env.subst("$BUILD_DIR")
archives = [os.path.join(build_dir, a) for a in whole_archives(link_fragments(build_dir))]

if archives:
    env.Append(LINKFLAGS=["-Wl,--whole-archive", *archives, "-Wl,--no-whole-archive"])
    print(f"pio_whole_archive: linking {len(archives)} archive(s) whole")
else:
    print("pio_whole_archive: WARNING no whole-archive components found in CMake link plan")
