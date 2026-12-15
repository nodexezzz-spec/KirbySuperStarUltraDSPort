#include <jni.h>
#include <string>

namespace {
constexpr int kEngineMajor = 0;
constexpr int kEngineMinor = 1;
}

extern "C" JNIEXPORT jstring JNICALL
Java_com_nodex_kirbyport_MainActivity_nativeGetStatus(JNIEnv* env, jclass) {
    const std::string status =
        "Motor nativo Android inicializado\n"
        "Renderer 2D: pendiente\n"
        "Sistema de escenas: pendiente\n"
        "Logica Kirby: aun no implementada\n"
        "No se esta ejecutando un emulador.";
    return env->NewStringUTF(status.c_str());
}

extern "C" JNIEXPORT jint JNICALL
Java_com_nodex_kirbyport_MainActivity_nativeGetEngineVersion(JNIEnv*, jclass) {
    return kEngineMajor * 100 + kEngineMinor;
}
