package com.josxtm.visorpr.features.feedback

import android.Manifest
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import android.os.Bundle
import android.speech.RecognitionListener
import android.speech.RecognizerIntent
import android.speech.SpeechRecognizer
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue

// Main-thread only; no fallback to a network speech service.
class LocalSpeech(private val context: Context) {
    var listening by mutableStateOf(false)
        private set
    var finishing by mutableStateOf(false)
        private set
    var partial by mutableStateOf("")
        private set
    var message by mutableStateOf("")
        private set
    private var recognizer: SpeechRecognizer? = null

    fun permissionDenied() { message = "Permiso de micrófono denegado. Puedes escribir." }
    fun start(onFinal: (String) -> Unit) {
        if (recognizer != null) return
        message = ""
        if (context.checkSelfPermission(Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) {
            permissionDenied(); return
        }
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.S) {
            message = "Dictado local requiere Android 12 o superior."; return
        }
        try {
            if (!SpeechRecognizer.isOnDeviceRecognitionAvailable(context)) {
                message = "No hay reconocimiento local disponible. Revisa el servicio y el idioma español."; return
            }
            val session = SpeechRecognizer.createOnDeviceSpeechRecognizer(context)
            recognizer = session
            partial = ""
            listening = true
            finishing = false
            session.setRecognitionListener(object : RecognitionListener {
                override fun onReadyForSpeech(params: Bundle?) {}
                override fun onBeginningOfSpeech() {}
                override fun onRmsChanged(rmsdB: Float) {}
                override fun onBufferReceived(buffer: ByteArray?) {}
                override fun onEndOfSpeech() {
                    if (recognizer === session) { listening = false; finishing = true }
                }
                override fun onPartialResults(results: Bundle?) {
                    if (recognizer === session) partial = results?.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION)?.firstOrNull().orEmpty()
                }
                override fun onResults(results: Bundle?) {
                    if (recognizer !== session) return
                    val text = results?.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION)?.firstOrNull().orEmpty()
                    release(false)
                    if (text.isNotBlank()) { onFinal(text); message = "Transcripción añadida" }
                    else message = "No se reconoció texto."
                }
                override fun onError(error: Int) {
                    if (recognizer !== session) return
                    release(false)
                    message = when(error) {
                        SpeechRecognizer.ERROR_NO_MATCH, SpeechRecognizer.ERROR_SPEECH_TIMEOUT -> "No se reconoció voz. Puedes reintentar."
                        SpeechRecognizer.ERROR_INSUFFICIENT_PERMISSIONS -> "Permiso de micrófono insuficiente."
                        SpeechRecognizer.ERROR_LANGUAGE_NOT_SUPPORTED, SpeechRecognizer.ERROR_LANGUAGE_UNAVAILABLE -> "Español no disponible localmente."
                        else -> "Dictado local no disponible (código $error). Puedes escribir."
                    }
                }
                override fun onEvent(eventType: Int, params: Bundle?) {}
            })
            session.startListening(Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH).apply {
                putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
                putExtra(RecognizerIntent.EXTRA_LANGUAGE, "es-ES")
                putExtra(RecognizerIntent.EXTRA_PARTIAL_RESULTS, true)
                putExtra(RecognizerIntent.EXTRA_PREFER_OFFLINE, true)
            })
        } catch (_: Exception) {
            release(true)
            message = "No se pudo iniciar el dictado local."
        }
    }
    fun stop() {
        val session = recognizer ?: return
        if (!listening) return
        listening = false; finishing = true
        try { session.stopListening() } catch (_: Exception) { release(true); message = "Dictado interrumpido." }
    }
    fun cancel() { release(true); message = "" }
    private fun release(cancel: Boolean) {
        val old = recognizer
        recognizer = null; listening = false; finishing = false; partial = ""
        if (cancel) runCatching { old?.cancel() }
        runCatching { old?.destroy() }
    }
}
