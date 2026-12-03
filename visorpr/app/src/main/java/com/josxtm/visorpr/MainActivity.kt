package com.josxtm.visorpr

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.compose.BackHandler
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.core.view.WindowCompat
import androidx.core.view.WindowInsetsCompat
import androidx.core.view.WindowInsetsControllerCompat
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.lifecycle.ViewModelProvider
import com.josxtm.visorpr.core.FeedbackScreen
import com.josxtm.visorpr.features.viewer.*
import com.josxtm.visorpr.features.repositories.RepositoryAccessViewModel
import com.josxtm.visorpr.features.repositories.RepositoryAccessDialog

class MainActivity : ComponentActivity() {
    private lateinit var fm1Query: Fm1QueryViewModel
    private var foreground by mutableStateOf(false)
    private var immersiveRequested=false

    private fun updateSystemBars(immersive:Boolean) {
        val controller=WindowCompat.getInsetsController(window,window.decorView)
        controller.systemBarsBehavior=if(immersive)
            WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE
        else WindowInsetsControllerCompat.BEHAVIOR_DEFAULT
        if(immersive) controller.hide(WindowInsetsCompat.Type.systemBars())
        else controller.show(WindowInsetsCompat.Type.systemBars())
    }

    override fun onWindowFocusChanged(hasFocus:Boolean) {
        super.onWindowFocusChanged(hasFocus)
        if(hasFocus && immersiveRequested) updateSystemBars(true)
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val positions = ViewModelProvider(this)[RelationPositions::class.java]
        fm1Query = ViewModelProvider(this)[Fm1QueryViewModel::class.java]
        val repositoryAccess = ViewModelProvider(this)[RepositoryAccessViewModel::class.java]
        val prefs = getSharedPreferences("offline_sample_viewer", MODE_PRIVATE)
        setContent {
            var repositoriesOpen by remember { mutableStateOf(false) }
            var liveMode by rememberSaveable { mutableStateOf(false) }
            val repositoryState by repositoryAccess.state.collectAsState()
            var dark by remember { mutableStateOf(prefs.getBoolean("dark", true)) }
            MaterialTheme(colorScheme = if (dark) agendaDarkColors else agendaLightColors) {
                var screen by rememberSaveable { mutableStateOf(FeedbackScreen.RELATIONS) }
                var fullscreen by rememberSaveable { mutableStateOf(false) }
                val immersive=fullscreen && screen==FeedbackScreen.RELATIONS
                BackHandler(enabled=immersive) { fullscreen=false }
                DisposableEffect(immersive,foreground) {
                    immersiveRequested=immersive && foreground
                    updateSystemBars(immersiveRequested)
                    onDispose { immersiveRequested=false; updateSystemBars(false) }
                }
                var pr by remember { mutableStateOf(OfflineSample.pulls.firstOrNull {
                    it.number == prefs.getInt("pr", -1)
                } ?: OfflineSample.pulls.first()) }
                var node by remember(pr) { mutableStateOf(prefs.getString("node-${pr.number}", null)
                    ?.takeIf { id -> id == pr.headId || id == pr.baseId } ?: pr.prId) }
                var fm1Mode by rememberSaveable { mutableStateOf(true) }
                var fm1Selection by rememberSaveable { mutableStateOf(prefs.getString("fm1-selection",null)) }
                var fm1Current by rememberSaveable { mutableStateOf(true) }
                var currentSelection by rememberSaveable { mutableStateOf<String?>(null) }
                val fm1State by fm1Query.state.collectAsState()
                val currentFm1Visible = !liveMode && fm1Mode && fm1Current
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
                val prMonitorActive=liveMode && foreground && !repositoriesOpen && repositoryState.connected && repositoryState.selectedId!=null
                DisposableEffect(prMonitorActive,repositoryState.sessionId,repositoryState.selectedId) {
                    repositoryAccess.setMonitorVisible(prMonitorActive)
                    onDispose { repositoryAccess.setMonitorVisible(false) }
                }
                LaunchedEffect(prMonitorActive,repositoryState.sessionId,repositoryState.selectedId) {
                    while(prMonitorActive) {
                        repositoryAccess.refreshMonitor()
                        kotlinx.coroutines.delay(60_000)
                    }
                }
                val workspace = if (liveMode) authorizedWorkspace(repositoryState) else null
                val snapshot = if (liveMode) authorizedSnapshot(repositoryState) else null
                var liveNumber by remember(workspace,repositoryState.sessionId) { mutableStateOf<Int?>(null) }
                val livePull = snapshot?.pulls?.firstOrNull { it.number == liveNumber } ?: snapshot?.pulls?.firstOrNull()
                val liveModel = if (snapshot != null && livePull != null) liveGraphPr(snapshot,livePull) else null
                var liveNode by remember(workspace,livePull?.number,livePull?.headSha) { mutableStateOf<String?>(null) }
                val effectiveNode = liveNode ?: liveModel?.prId
                Surface(Modifier.fillMaxSize(), color = MaterialTheme.colorScheme.background) {
                    val renderViewer: @Composable () -> Unit = {
                        Viewer(screen, pr, node, positions, navigate = {
                            screen = it
                            if(it!=FeedbackScreen.RELATIONS) fullscreen=false
                            prefs.edit().putString("screen", it.name).apply()
                        }, selectPr = {
                            pr = it
                            prefs.edit().putInt("pr", it.number).apply()
                        }, selectNode = {
                            node = it
                            prefs.edit().putString("node-${pr.number}", it).apply()
                        }, openFeedback = {}, dark = dark, toggleTheme = {
                            dark = !dark
                            prefs.edit().putBoolean("dark", dark).apply()
                        }, openRepositories = { repositoriesOpen = true }, fm1Mode = fm1Mode, selectFm1Mode = {
                            fm1Mode = it
                            prefs.edit().putBoolean("fm1-mode",it).apply()
                        }, fm1Selection = fm1Selection, selectFm1 = {
                            fm1Selection = it
                            prefs.edit().putString("fm1-selection",it).apply()
                        }, liveState = if (liveMode) repositoryState else null,
                            onLiveRefresh = repositoryAccess::refreshMonitor,
                            onLiveChecks = repositoryAccess::readChecks,
                            onExitLive = { liveMode = false }, liveNumber = livePull?.number,
                            onLiveNumber = { liveNumber = it }, liveNode = effectiveNode,
                            onLiveNode = { liveNode = it }, liveFeedbackEnabled = false,
                            fm1Current = fm1Current, onFm1Current = { enabled ->
                                fm1Current = enabled
                                currentSelection = null
                            }, fm1QueryState = fm1State,
                            fm1CurrentSelection = currentSelection, onFm1CurrentSelection = { currentSelection = it },
                            onFm1Query = { fm1Query.refresh() },
                            onFm1Auto = fm1Query::setAuto, onFm1Interval = fm1Query::setInterval,
                            onFm1AnimationDone = fm1Query::finishAnimation, fm1Active = fm1Active,
                            immersive=immersive,onImmersive={fullscreen=it})
                    }
                    Box(Modifier.fillMaxSize().then(if(immersive)
                        Modifier.windowInsetsPadding(WindowInsets.displayCutout)
                        else Modifier.safeDrawingPadding().imePadding())) { renderViewer() }
                }
                if (repositoriesOpen) RepositoryAccessDialog(repositoryAccess, onOpenViewer = {
                    fullscreen=false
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
        super.onStop()
    }
}
