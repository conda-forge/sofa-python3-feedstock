"""Scene loaded by runSofa: checks the embedded interpreter and reports to a file.

runSofa returns 0 even when the plugin or the scene fails to load, so success is
the presence of the report, written at the last step, and not the exit code.
"""
import json
import os
import sys

import math  # noqa: F401  (stdlib extension module)
import numpy as np
import Sofa.Core

STEPS = 5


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


class Report(Sofa.Core.Controller):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.steps = 0

    def onAnimateEndEvent(self, event):
        self.steps += 1
        if self.steps != STEPS:
            return
        env = os.path.realpath(os.environ["CONDA_PREFIX"])
        libs = loaded_libpythons()
        assert os.path.realpath(sys.prefix) == env, sys.prefix
        # exactly one runtime, and the one of this environment
        assert len(libs) == 1 and libs[0].startswith(env + os.sep), libs
        with open(os.environ["RUNSOFA_REPORT"], "w") as f:
            json.dump({"python": sys.version, "numpy": np.__version__, "libpython": libs}, f)


def createScene(root):
    root.addObject("DefaultAnimationLoop")
    root.addObject(Report(name="report"))
