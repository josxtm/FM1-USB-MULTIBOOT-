#include <jni.h>
#include <stddef.h>
#include <stdint.h>

extern void *flow_open(const uint8_t *, size_t);
extern void flow_close(void *);
extern int flow_event(void *, int, int, float);
extern int flow_render(void *, float *, size_t);
#define METHOD(name) Java_org_fm1_flowlab_Lab_##name
JNIEXPORT jlong JNICALL METHOD(openSynth)(JNIEnv *env, jclass cls,
                                          jbyteArray data) {
  jsize n = (*env)->GetArrayLength(env, data);
  jbyte *p = (*env)->GetByteArrayElements(env, data, NULL);
  if (!p) return 0;
  void *s = flow_open((const uint8_t *)p, n);
  (*env)->ReleaseByteArrayElements(env, data, p, JNI_ABORT);
  return (jlong)(intptr_t)s;
}
JNIEXPORT void JNICALL METHOD(closeSynth)(JNIEnv *env, jclass cls, jlong h) {
  flow_close((void *)(intptr_t)h);
}
JNIEXPORT jint JNICALL METHOD(event)(JNIEnv *env, jclass cls, jlong h,
                                     jint kind, jint i, jfloat v) {
  return flow_event((void *)(intptr_t)h, kind, i, v);
}
JNIEXPORT jint JNICALL METHOD(render)(JNIEnv *env, jclass cls, jlong h,
                                      jfloatArray samples) {
  float out[512];
  if ((*env)->GetArrayLength(env, samples) != 512) return -1;
  int count = flow_render((void *)(intptr_t)h, out, 256);
  if (count == 256) (*env)->SetFloatArrayRegion(env, samples, 0, 512, out);
  return count;
}
