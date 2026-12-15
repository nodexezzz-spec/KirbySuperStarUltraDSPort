#include <jni.h>
#include <string>

extern "C" bool kirby_nds_runtime_bind_thread();

namespace {
constexpr int kEngineMajor = 0;
constexpr int kEngineMinor = 2;
}

extern "C" JNIEXPORT jstring JNICALL
Java_com_nodex_kirbyport_MainActivity_nativeGetStatus(JNIEnv* env, jclass) {
    static const bool runtime_bound = kirby_nds_runtime_bind_thread();
    const std::string status = runtime_bound
        ? "ndsrecomp DS runtime: enlazado al motor JNI\\n"
          "ABI de dispatch ARM9/ARM7: conectado\\n"
          "Arranque de ROM: pendiente\\n"
          "Bancos Kirby: pendientes de integrar\\n"
          "Video, audio y controles Android: pendientes."
        : "No se pudo enlazar el runtime ndsrecomp.";
    return env->NewStringUTF(status.c_str());
}

extern "C" JNIEXPORT jint JNICALL
Java_com_nodex_kirbyport_MainActivity_nativeGetEngineVersion(JNIEnv*, jclass) {
    return kEngineMajor * 100 + kEngineMinor;
}
