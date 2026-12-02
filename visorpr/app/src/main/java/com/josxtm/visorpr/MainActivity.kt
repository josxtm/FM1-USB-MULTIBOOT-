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
    private lateinit var scopedFeedback: ScopedTextFeedbackViewModel
    private lateinit var speech: LocalSpeech
    private lateinit var fm1Query: Fm1QueryViewModel
    private var foreground by mutableStateOf(false)

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        feedback = ViewModelProvider(this)[FeedbackViewModel::class.java]
        scopedFeedback = ViewModelProvider(this)[ScopedTextFeedbackViewModel::class.java]
        val positions = ViewModelProvider(this)[RelationPositions::class.java]
        fm1Query = ViewModelProvider(this)[Fm1QueryViewModel::class.java]
        val repositoryAccess = ViewModelProvider(this)[RepositoryAccessViewModel::class.java]
        val feedbackAuthorization = ViewModelProvider(this)[FeedbackAuthorizationViewModel::class.java]
        val prefs = getSharedPreferences("offline_sample_viewer", MODE_PRIVATE)
        speech = LocalSpeech(this)
        setContent {
            var repositoriesOpen by remember { mutableStateOf(false) }
            var liveMode by remember { mutableStateOf(false) }
            val repositoryState by repositoryAccess.state.collectAsState()
            val writerState by feedbackAuthorization.state.collectAsState()
            val readerIdentity = feedbackReaderIdentity(repositoryState)
            var writerOpen by remember(readerIdentity) { mutableStateOf(false) }
            LaunchedEffect(repositoryAccess,feedbackAuthorization) {
                repositoryAccess.state.collect { state ->
                    feedbackAuthorization.updateReader(feedbackReaderIdentity(state))
                }
            }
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
                var fm1Current by remember { mutableStateOf(false) }
                var currentSelection by remember { mutableStateOf<String?>(null) }
                val fm1State by fm1Query.state.collectAsState()
                val currentFm1Visible = !liveMode && screen == FeedbackScreen.RELATIONS && fm1Mode && fm1Current
                val fm1Active = currentFm1Visible && foreground && !repositoriesOpen
                DisposableEffect(fm1Active) {
                    fm1Query.setVisible(fm1Active)
                    onDispose { fm1Query.setVisible(false) }
                }
                LaunchedEffect(fm1Active,fm1State.autoEnabled,fm1State.intervalSeconds) {
                    while(fm1Active && fm1State.autoEnabled) {
                        kotlinx.coroutines.delay(fm1State.intervalSeconds * 1000L)
                        fm1Query.refresh()
                    }
                }
                val current = FeedbackContext("local-lab", "visorpr-lab", screen,
                    if (screen == FeedbackScreen.RELATIONS && fm1Mode) "FM1 histórico / ${fm1Selection ?: "topología"}"
                    else if (screen == FeedbackScreen.RELATIONS) "PR #${pr.number} / $node" else "PR #${pr.number}")
                val workspace = if (liveMode) authorizedWorkspace(repositoryState) else null
                val snapshot = if (liveMode) authorizedSnapshot(repositoryState) else null
                // Local text notes may contain sensitive material. Private repositories
                // stay disabled pending the additional storage protection policy.
                val lease = remember(workspace,repositoryState.sessionId,snapshot?.repository?.private) {
                    if (workspace != null && repositoryState.sessionId != null && snapshot?.repository?.private == false)
                        EditorLease(workspace,java.util.UUID.randomUUID()) else null
                }
                var liveNumber by remember(workspace,repositoryState.sessionId) { mutableStateOf<Int?>(null) }
                val livePull = snapshot?.pulls?.firstOrNull { it.number == liveNumber } ?: snapshot?.pulls?.firstOrNull()
                val liveModel = if (snapshot != null && livePull != null) liveGraphPr(snapshot,livePull) else null
                var liveNode by remember(workspace,livePull?.number,livePull?.headSha) { mutableStateOf<String?>(null) }
                val effectiveNode = liveNode ?: liveModel?.prId
                val liveContext = workspace?.feedback(screen,livePull?.let {
                    if (screen == FeedbackScreen.RELATIONS) "PR #${it.number} / ${effectiveNode.orEmpty()}" else "PR #${it.number}"
                })
                val scopedState by scopedFeedback.state.collectAsState()
                DisposableEffect(lease) {
                    onDispose { lease?.let(scopedFeedback::deactivate); speech.cancel() }
                }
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
                            onExitLive = { liveMode = false }, liveNumber = livePull?.number,
                            onLiveNumber = { liveNumber = it }, liveNode = effectiveNode,
                            onLiveNode = { liveNode = it }, liveFeedbackEnabled = lease != null,
                            fm1Current = fm1Current, onFm1Current = { enabled ->
                                speech.cancel()
                                feedback.flush()
                                fm1Current = enabled
                                currentSelection = null
                            }, fm1QueryState = fm1State,
                            fm1CurrentSelection = currentSelection, onFm1CurrentSelection = { currentSelection = it },
                            onFm1Query = { fm1Query.refresh() },
                            onFm1Auto = fm1Query::setAuto, onFm1Interval = fm1Query::setInterval,
                            onFm1AnimationDone = fm1Query::finishAnimation, fm1Active = fm1Active)
                    }
                    if (liveMode) {
                        if (lease != null && liveContext != null) {
                            key(lease) {
                                val active = scopedState.takeIf { it.lease == lease }
                                val editor = active?.editor ?: FeedbackEditorState()
                                val verificationId=writerState.verificationId
                                fun currentBinding():FeedbackAppBinding? {
                                    val now=repositoryAccess.state.value
                                    val repo=authorizedSnapshot(now)?.repository
                                    if(authorizedWorkspace(now)!=lease.workspace ||
                                        now.sessionId!=repositoryState.sessionId || repo?.private!=false ||
                                        repo.fullName!=snapshot?.repository?.fullName) return null
                                    return feedbackAuthorization.verifiedBinding(feedbackReaderIdentity(now),verificationId)
                                        ?.takeIf { it.destination.repositoryId!=lease.workspace.repositoryId }
                                }
                                FeedbackOverlay(editor, { text -> scopedFeedback.edit(lease,editor.draft?.id,text) },
                                    { scopedFeedback.retry(lease,liveContext) }, scopedFeedback::flush,
                                    speech, active?.attachments ?: emptyList(), active?.mediaBusy ?: false,
                                    active?.mediaMessage.orEmpty(),
                                    { scopedFeedback.addAttachment(lease,editor.draft?.id,it) },
                                    { scopedFeedback.removeAttachment(lease,editor.draft?.id,it) },
                                    { scopedFeedback.addCapture(lease,editor.draft?.id,it) },
                                    { id,key -> scopedFeedback.preview(lease,id,key) },
                                    active?.history ?: emptyList(), active?.message.orEmpty(),
                                    { scopedFeedback.history(lease) }, { scopedFeedback.open(lease,it) },
                                    { scopedFeedback.create(lease,liveContext) }, liveContext,
                                    { scopedFeedback.activate(lease,it) }, modifier=Modifier.safeDrawingPadding().imePadding(),
                                    allowMedia=true, allowDictation=true,
                                    reviewRepository=snapshot?.repository?.fullName,
                                    writerState=writerState.takeIf { readerIdentity!=null },
                                    onWriterSettings=if(readerIdentity!=null) ({
                                        speech.cancel()
                                        scopedFeedback.flush()
                                        writerOpen=true
                                    }) else null,
                                    onReviewCandidate={ id,revision,keys,includeContext ->
                                        val before=repositoryAccess.state.value
                                        val currentRepo=authorizedSnapshot(before)?.repository
                                        if(authorizedWorkspace(before)!=lease.workspace ||
                                            before.sessionId!=repositoryState.sessionId || currentRepo?.private!=false ||
                                            currentRepo.fullName!=snapshot?.repository?.fullName) null
                                        else {
                                            val prepared=scopedFeedback.reviewCandidate(lease,id,revision,keys,
                                                currentRepo.fullName.takeIf { includeContext })
                                            val after=repositoryAccess.state.value
                                            prepared?.takeIf { authorizedWorkspace(after)==lease.workspace &&
                                                after.sessionId==before.sessionId &&
                                                authorizedSnapshot(after)?.repository==currentRepo }
                                        }
                                    },
                                    onReviewStatus={ id,hash ->
                                        val binding=currentBinding()
                                        if(binding==null) null else scopedFeedback.reviewSyncStatus(lease,id,hash,binding) {
                                            currentBinding()==binding
                                        }
                                    },
                                    onStageReviewed={ id,revision,keys,includeContext,hash ->
                                        val binding=currentBinding()
                                        if(binding==null) null else scopedFeedback.stageReviewed(lease,id,revision,keys,
                                            snapshot?.repository?.fullName?.takeIf { includeContext },hash,binding,true) {
                                            currentBinding()==binding
                                        }
                                    },
                                    onDeliverReviewed={ id,revision,keys,includeContext,hash ->
                                        val binding=currentBinding()
                                        if(binding==null || !foreground) null
                                        else scopedFeedback.deliverReviewed(lease,id,revision,keys,
                                            snapshot?.repository?.fullName?.takeIf { includeContext },hash,binding,
                                            scopeCurrent={foreground && currentBinding()==binding},
                                            transportFor={ guard ->
                                                feedbackAuthorization.verifiedTransport(
                                                    feedbackReaderIdentity(repositoryAccess.state.value),verificationId,id,guard)
                                            })
                                    }) { openFeedback -> renderViewer(openFeedback) }
                            }
                        } else Box(Modifier.fillMaxSize().safeDrawingPadding().imePadding()) { renderViewer {} }
                    } else if (currentFm1Visible) {
                        // Never capture a current FM1 query into an historical note.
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
                if(writerOpen && readerIdentity!=null) {
                    FeedbackAuthorizationDialog(readerIdentity,writerState,
                        onConnect={ config ->
                            val current=feedbackReaderIdentity(repositoryAccess.state.value)
                            feedbackAuthorization.updateReader(current)
                            if(current==readerIdentity) feedbackAuthorization.connect(config)
                        },
                        onDisconnect=feedbackAuthorization::disconnect,
                        onClose={
                            if(feedbackAuthorization.state.value.phase!=FeedbackAuthorizationPhase.VERIFIED)
                                feedbackAuthorization.disconnect()
                            writerOpen=false
                        })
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

    override fun onStart() {
        super.onStart()
        foreground = true
    }
    override fun onStop() {
        foreground = false
        fm1Query.setVisible(false)
        speech.cancel()
        feedback.flush()
        scopedFeedback.flush()
        super.onStop()
    }
}
