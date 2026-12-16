"""Run by test_embed.c in the interpreter that the plugin embeds."""
import os
import runpy
import sys


def loaded_libpythons():
    if sys.platform == "darwin":
        import ctypes
        libc = ctypes.CDLL(None)
        libc._dyld_get_image_name.restype = ctypes.c_char_p
        libc._dyld_get_image_name.argtypes = [ctypes.c_uint32]
        paths = [libc._dyld_get_image_name(i) for i in range(libc._dyld_image_count())]
        paths = [os.fsdecode(p) for p in paths if p]
    else:
        with open("/proc/self/maps") as maps:
            paths = [line.split(maxsplit=5)[-1].strip() for line in maps]
    return sorted({os.path.realpath(p) for p in paths
                   if os.path.basename(p).startswith("libpython")})


env = os.path.realpath(os.environ["CONDA_PREFIX"])
libs = loaded_libpythons()
print("prefix", sys.prefix, "libpython", libs, flush=True)
assert os.path.realpath(sys.prefix) == env, sys.prefix
# exactly one runtime, and the one of this environment
assert len(libs) == 1 and libs[0].startswith(env + os.sep), libs

# then the same scene as in the python executable
runpy.run_path("run_test_sofapython3.py", run_name="__main__")
sys.stdout.flush()
