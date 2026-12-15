#include "state.h"

// Bind the upstream dispatch runtime to the calling native thread. This is a
// real call into ndsrecomp's runtime_arm.cpp; it does not boot a cartridge.
extern "C" bool kirby_nds_runtime_bind_thread() {
    nds_dispatch_bind_thread();
    return true;
}
