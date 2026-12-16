/* Load the plugin like runSofa does, from a program that knows nothing about Python.
 *
 * runSofa itself cannot be used here: sofa-app depends on sofa-glfw, which depends on
 * this package. It is tested in the sofa-app feedstock.
 */
#include <dlfcn.h>
#include <stdio.h>
#include <unistd.h>

static void *find(void *lib, const char *name)
{
    void *symbol = dlsym(lib, name);
    if (!symbol) {
        fprintf(stderr, "%s\n", dlerror());
        _exit(3);
    }
    return symbol;
}

int main(int argc, char **argv)
{
    if (argc != 2) return 2;
    /* same flags as sofa::helper::system::DynamicLibrary */
    void *plugin = dlopen(argv[1], RTLD_NOW | RTLD_GLOBAL);
    if (!plugin) {
        fprintf(stderr, "%s\n", dlerror());
        return 3;
    }
    ((void (*)(void))find(plugin, "initExternalModule"))(); /* starts the interpreter */
    ((int (*)(void))find(plugin, "PyGILState_Ensure"))();
    int status = ((int (*)(const char *))find(plugin, "PyRun_SimpleString"))(
        "import runpy; runpy.run_path('test_embed.py', run_name='__main__')");
    printf("embedded interpreter: %s\n", status ? "FAILED" : "OK");
    fflush(stdout);
    _exit(status != 0); /* leave without the teardown that runSofa does */
}
