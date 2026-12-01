package com.josxtm.visorpr

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.lifecycle.ViewModelProvider
import com.josxtm.visorpr.features.feedback.FeedbackOverlay
import com.josxtm.visorpr.features.feedback.FeedbackViewModel
import com.josxtm.visorpr.features.feedback.LocalSpeech

// Explicitly marked lab, not a reconstruction of Agenda.
class MainActivity : ComponentActivity() {
    private lateinit var feedback: FeedbackViewModel
    private lateinit var speech: LocalSpeech
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        feedback = ViewModelProvider(this)[FeedbackViewModel::class.java]
        speech = LocalSpeech(this)
        setContent {
            MaterialTheme(colorScheme = darkColorScheme()) {
                Surface(Modifier.fillMaxSize()) {
                    val state by feedback.state.collectAsState()
                    val attachments by feedback.attachments.collectAsState()
                    val attachmentBusy by feedback.attachmentBusy.collectAsState()
                    val attachmentMessage by feedback.attachmentMessage.collectAsState()
                    val history by feedback.history.collectAsState()
                    val historyMessage by feedback.historyMessage.collectAsState()
                    FeedbackOverlay(state, feedback::edit, feedback::retry, feedback::flush,
                        speech, attachments, attachmentBusy, attachmentMessage,
                        feedback::addAttachment, feedback::removeAttachment,
                        feedback::addCapture, feedback::preview, history, historyMessage,
                        feedback::refreshHistory, feedback::openDraft, feedback::newDraft,
                        modifier = Modifier.safeDrawingPadding().imePadding()) {
                        var touches by remember { mutableIntStateOf(0) }
                        Column(Modifier.fillMaxSize().padding(16.dp), horizontalAlignment = Alignment.CenterHorizontally,
                            verticalArrangement = Arrangement.Center) {
                            Text("VisorPR · Laboratorio de desarrollo")
                            Text("GUI original de Agenda pendiente")
                            Button(onClick = { touches++ }) { Text("Prueba de fondo: $touches") }
                            Text("Sin acceso a GitHub · Datos locales")
                        }
                    }
                }
            }
        }
    }
    override fun onStop() {
        speech.cancel()
        feedback.flush()
        super.onStop()
    }
}
