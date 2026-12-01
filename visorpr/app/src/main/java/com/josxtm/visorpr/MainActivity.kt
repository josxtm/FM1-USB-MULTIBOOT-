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

// Explicitly marked lab, not a reconstruction of Agenda.
class MainActivity : ComponentActivity() {
    private lateinit var feedback: FeedbackViewModel
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        feedback = ViewModelProvider(this)[FeedbackViewModel::class.java]
        setContent {
            MaterialTheme(colorScheme = darkColorScheme()) {
                Surface(Modifier.fillMaxSize()) {
                    val state by feedback.state.collectAsState()
                    FeedbackOverlay(state, feedback::edit, feedback::retry, feedback::flush,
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
        feedback.flush()
        super.onStop()
    }
}
