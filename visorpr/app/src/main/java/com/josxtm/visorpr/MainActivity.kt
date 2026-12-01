package com.josxtm.visorpr

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.lifecycle.ViewModelProvider
import com.josxtm.visorpr.core.FeedbackContext
import com.josxtm.visorpr.core.FeedbackScreen
import com.josxtm.visorpr.features.feedback.*
import com.josxtm.visorpr.features.viewer.*
import com.josxtm.visorpr.features.repositories.RepositoryAccessViewModel
import com.josxtm.visorpr.features.repositories.RepositoryAccessDialog

class MainActivity : ComponentActivity() {
    private lateinit var feedback: FeedbackViewModel
    private lateinit var speech: LocalSpeech

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        feedback = ViewModelProvider(this)[FeedbackViewModel::class.java]
        val positions = ViewModelProvider(this)[RelationPositions::class.java]
        val repositoryAccess = ViewModelProvider(this)[RepositoryAccessViewModel::class.java]
        val prefs = getSharedPreferences("offline_sample_viewer", MODE_PRIVATE)
        speech = LocalSpeech(this)
        setContent {
            var repositoriesOpen by remember { mutableStateOf(false) }
            var liveMode by remember { mutableStateOf(false) }
            val repositoryState by repositoryAccess.state.collectAsState()
            var dark by remember { mutableStateOf(prefs.getBoolean("dark", true)) }
            MaterialTheme(colorScheme = if (dark) agendaDarkColors else agendaLightColors) {
                var screen by remember { mutableStateOf(if (prefs.getString("screen", null) == "RELATIONS")
                    FeedbackScreen.RELATIONS else FeedbackScreen.AGENDA) }
                var pr by remember { mutableStateOf(OfflineSample.pulls.firstOrNull {
                    it.number == prefs.getInt("pr", -1)
                } ?: OfflineSample.pulls.first()) }
                var node by remember(pr) { mutableStateOf(prefs.getString("node-${pr.number}", null)
                    ?.takeIf { id -> id == pr.headId || id == pr.baseId } ?: pr.prId) }
                var fm1Mode by remember { mutableStateOf(prefs.getBoolean("fm1-mode",false)) }
                var fm1Selection by remember { mutableStateOf(prefs.getString("fm1-selection",null)) }
                val current = FeedbackContext("local-lab", "visorpr-lab", screen,
                    if (screen == FeedbackScreen.RELATIONS && fm1Mode) "FM1 histórico / ${fm1Selection ?: "topología"}"
                    else if (screen == FeedbackScreen.RELATIONS) "PR #${pr.number} / $node" else "PR #${pr.number}")
                val state by feedback.state.collectAsState()
                val attachments by feedback.attachments.collectAsState()
                val attachmentBusy by feedback.attachmentBusy.collectAsState()
                val attachmentMessage by feedback.attachmentMessage.collectAsState()
                val history by feedback.history.collectAsState()
                val historyMessage by feedback.historyMessage.collectAsState()
                Surface(Modifier.fillMaxSize(), color = MaterialTheme.colorScheme.background) {
                    val renderViewer: @Composable (() -> Unit) -> Unit = { openFeedback ->
                        Viewer(screen, pr, node, positions, navigate = {
                            screen = it
                            prefs.edit().putString("screen", it.name).apply()
                        }, selectPr = {
                            pr = it
                            prefs.edit().putInt("pr", it.number).apply()
                        }, selectNode = {
                            node = it
                            prefs.edit().putString("node-${pr.number}", it).apply()
                        }, openFeedback = openFeedback, dark = dark, toggleTheme = {
                            dark = !dark
                            prefs.edit().putBoolean("dark", dark).apply()
                        }, openRepositories = { repositoriesOpen = true }, fm1Mode = fm1Mode, selectFm1Mode = {
                            fm1Mode = it
                            prefs.edit().putBoolean("fm1-mode",it).apply()
                        }, fm1Selection = fm1Selection, selectFm1 = {
                            fm1Selection = it
                            prefs.edit().putString("fm1-selection",it).apply()
                        }, liveState = if (liveMode) repositoryState else null,
                            onLiveRefresh = repositoryAccess::readPulls,
                            onLiveChecks = repositoryAccess::readChecks,
                            onExitLive = { liveMode = false })
                    }
                    if (liveMode) {
                        // Do not record authorized repository content in the offline
                        // feedback workspace. Re-enable only after account-scoped storage.
                        Box(Modifier.fillMaxSize().safeDrawingPadding().imePadding()) { renderViewer {} }
                    } else {
                        FeedbackOverlay(state, feedback::edit, feedback::retry, feedback::flush,
                            speech, attachments, attachmentBusy, attachmentMessage,
                            feedback::addAttachment, feedback::removeAttachment,
                            feedback::addCapture, feedback::preview, history, historyMessage,
                            feedback::refreshHistory, feedback::openDraft, { feedback.newDraft(current) },
                            current, feedback::activate, modifier = Modifier.safeDrawingPadding().imePadding()) { openFeedback ->
                            renderViewer(openFeedback)
                        }
                    }
                }
                if (repositoriesOpen) RepositoryAccessDialog(repositoryAccess, onOpenViewer = {
                    speech.cancel()
                    feedback.flush()
                    liveMode = true
                    screen = FeedbackScreen.AGENDA
                    repositoriesOpen = false
                }) { repositoriesOpen = false }
            }
        }
    }

    override fun onStop() {
        speech.cancel()
        feedback.flush()
        super.onStop()
    }
}
