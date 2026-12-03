package com.josxtm.visorpr.features.viewer

import android.content.ActivityNotFoundException
import android.content.Intent
import android.net.Uri
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.josxtm.visorpr.core.FeedbackScreen
import com.josxtm.visorpr.core.PrLifecycle
import com.josxtm.visorpr.features.repositories.RepositoryAccessState
import java.time.Instant
import java.time.ZoneOffset
import java.time.format.DateTimeFormatter
import java.util.Locale

val agendaDarkColors = darkColorScheme(
    background = Color(0xFF0B1110), onBackground = Color(0xFFF1F6F3),
    surface = Color(0xFF141C1A), onSurface = Color(0xFFF1F6F3),
    surfaceVariant = Color(0xFF192421), onSurfaceVariant = Color(0xFFB4C0BA),
    primary = Color(0xFF69D9B6), onPrimary = Color(0xFF0B1110),
    primaryContainer = Color(0xFF183A30), onPrimaryContainer = Color(0xFFF1F6F3),
    outline = Color(0xFF293833), error = Color(0xFFFF9A8E)
)

val agendaLightColors = lightColorScheme(
    background = Color(0xFFEFF0E9), onBackground = Color(0xFF171A16),
    surface = Color.White, onSurface = Color(0xFF171A16),
    surfaceVariant = Color(0xFFF8F8F3), onSurfaceVariant = Color(0xFF5F655B),
    primary = Color(0xFF586D08), onPrimary = Color.White,
    primaryContainer = Color(0xFFF0F6D4), onPrimaryContainer = Color(0xFF171A16),
    outline = Color(0xFFE2E4DA), error = Color(0xFFA63D35)
)

private val dateFormat = DateTimeFormatter.ofPattern("dd/MM/yyyy · HH:mm 'UTC'", Locale.ROOT).withZone(ZoneOffset.UTC)
private fun date(iso: String): String = dateFormat.format(Instant.parse(iso))

@Composable
fun Viewer(
    screen: FeedbackScreen, pr: SamplePr, selectedNode: String, positions: RelationPositions,
    navigate: (FeedbackScreen) -> Unit, selectPr: (SamplePr) -> Unit, selectNode: (String) -> Unit,
    openFeedback: () -> Unit, dark: Boolean, toggleTheme: () -> Unit, openRepositories: () -> Unit,
    fm1Mode: Boolean, selectFm1Mode: (Boolean) -> Unit, fm1Selection: String?, selectFm1: (String?) -> Unit,
    liveState: RepositoryAccessState? = null, onLiveRefresh: () -> Unit = {},
    onLiveChecks: (Int) -> Unit = {}, onExitLive: () -> Unit = {},
    liveNumber: Int? = null, onLiveNumber: (Int) -> Unit = {},
    liveNode: String? = null, onLiveNode: (String) -> Unit = {},
    liveFeedbackEnabled: Boolean = false,
    fm1Current: Boolean = false, onFm1Current: (Boolean) -> Unit = {},
    fm1QueryState: Fm1QueryState = Fm1QueryState(),
    fm1CurrentSelection: String? = null, onFm1CurrentSelection: (String?) -> Unit = {},
    onFm1Query: () -> Unit = {},
    onFm1Auto: (Boolean) -> Unit = {}, onFm1Interval: (Int) -> Unit = {},
    onFm1AnimationDone: (Long) -> Unit = {}, fm1Active: Boolean = false,
    immersive:Boolean=false,onImmersive:(Boolean)->Unit={}
) {
    val context = LocalContext.current
    var linkError by remember(pr) { mutableStateOf(false) }
    val openSource: () -> Unit = {
        try {
            context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(pr.url)))
            linkError = false
        } catch (_: ActivityNotFoundException) {
            linkError = true
        }
    }
    val body: @Composable () -> Unit = {
        if (liveState != null) {
            LiveRepositoryBody(liveState,screen,positions,navigate,openRepositories,onLiveRefresh,onLiveChecks,onExitLive,
                liveNumber,onLiveNumber,liveNode,onLiveNode,liveFeedbackEnabled,immersive=immersive)
        } else Column(Modifier.fillMaxSize().padding(if(immersive) 0.dp else 10.dp), verticalArrangement = Arrangement.spacedBy(if(immersive) 0.dp else 6.dp)) {
            if(!immersive) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text(if (fm1Mode && fm1Current)
                    "MWAVE-FM1 · estado publicado" else "Muestra sin conexión · " + date(OfflineSample.observedAt),
                    modifier = Modifier.weight(1f), style = MaterialTheme.typography.labelMedium, color = MaterialTheme.colorScheme.primary)
                TextButton(onClick = openRepositories) { Text("Repositorios") }
            }
            Row(verticalAlignment = Alignment.CenterVertically) {
                    FilterChip(selected = !fm1Mode, onClick = { selectFm1Mode(false) },
                        modifier = Modifier.semantics { contentDescription = "Modo PR" }, label = { Text("PR") })
                    Spacer(Modifier.width(6.dp))
                    FilterChip(selected = fm1Mode && !fm1Current, onClick = { selectFm1Mode(true); onFm1Current(false) }, label = { Text("FM1 histórico") })
                    Spacer(Modifier.width(6.dp))
                    FilterChip(selected = fm1Mode && fm1Current, onClick = { selectFm1Mode(true); onFm1Current(true) }, label = { Text("FM1 actual") })
                }
            }
            if (screen == FeedbackScreen.RELATIONS) {
                if (fm1Mode && fm1Current) Fm1RelationsView(fm1CurrentSelection,onFm1CurrentSelection,positions,fm1QueryState,onFm1Query,
                    onFm1Auto,onFm1Interval,onFm1AnimationDone,fm1Active,immersive=immersive)
                else if (fm1Mode) Fm1RelationsView(fm1Selection, selectFm1, positions,immersive=immersive)
                else RelationsView(pr, selectedNode, selectNode, positions,immersive=immersive)
            } else if (fm1Mode && fm1Current) {
                Fm1ModuleAgenda(fm1QueryState,onFm1Query,onFm1Auto,onFm1Interval)
            } else {
                Column(Modifier.verticalScroll(rememberScrollState()), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Text("Agenda de PR", style = MaterialTheme.typography.headlineSmall)
                    Text(OfflineSample.repository, style = MaterialTheme.typography.bodyMedium)
                    OfflineSample.pulls.forEach { item ->
                        val active = item.number == pr.number
                        val shape = RoundedCornerShape(18.dp)
                        Surface(shape = shape, color = if (active) MaterialTheme.colorScheme.surfaceVariant else MaterialTheme.colorScheme.surface,
                            modifier = Modifier.fillMaxWidth().border(1.dp, if (active) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.outline, shape)) {
                            Column {
                                Column(Modifier.fillMaxWidth().clickable(role = Role.Button) { selectPr(item) }.padding(12.dp)) {
                                    val status = when (item.lifecycle) {
                                        PrLifecycle.OPEN -> "Abierta"
                                        PrLifecycle.MERGED -> "Fusionada"
                                        PrLifecycle.DRAFT -> "Borrador"
                                        PrLifecycle.CLOSED -> "Cerrada"
                                        PrLifecycle.UNKNOWN -> "Sin determinar"
                                    }
                                    Text("#${item.number} · $status", color = MaterialTheme.colorScheme.primary, fontWeight = FontWeight.Bold)
                                    Text(item.title, style = MaterialTheme.typography.titleMedium)
                                }
                                if (active) {
                                    Column(Modifier.padding(start = 12.dp, end = 12.dp, bottom = 8.dp)) {
                                        Text("${item.author} · " + date(item.updated), style = MaterialTheme.typography.labelMedium)
                                        Text("Origen · ${item.head}\nDestino · ${item.base}", style = MaterialTheme.typography.bodyMedium)
                                        Text("Commit · ${item.sha.take(12)}", style = MaterialTheme.typography.bodyMedium)
                                        Text("CI y revisión sin datos en esta muestra", color = MaterialTheme.colorScheme.onSurfaceVariant)
                                        Row {
                                            TextButton(onClick = { navigate(FeedbackScreen.RELATIONS) }) { Text("Ver relaciones") }
                                            TextButton(onClick = openSource) { Text("Abrir PR en GitHub") }
                                        }
                                        if (linkError) Text("No hay una aplicación para abrir el enlace.", color = MaterialTheme.colorScheme.error)
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    BoxWithConstraints(Modifier.fillMaxSize().background(MaterialTheme.colorScheme.background).padding(if(immersive) 0.dp else 6.dp)) {
        val wide = maxWidth >= 900.dp
        val side = wide || (maxWidth >= 580.dp && maxHeight < 520.dp)
        val nav: @Composable () -> Unit = {
            val lime = Color(0xFFD9EE43)
            val charcoal = Color(0xFF171A16)
            @Composable fun entry(label: String, symbol: String, selected: Boolean, action: () -> Unit) {
                val shape = RoundedCornerShape(13.dp)
                val width = if (side) Modifier.fillMaxWidth() else Modifier
                Surface(shape = shape, modifier = width.padding(2.dp),
                    color = if (selected) lime else charcoal,
                    contentColor = if (selected) charcoal else Color(0xFFC4C9BD)) {
                    Row(Modifier.clickable(role = Role.Tab, onClick = action).heightIn(min = 44.dp)
                        .padding(horizontal = 8.dp), verticalAlignment = Alignment.CenterVertically) {
                        if (side) {
                            Text(symbol, fontWeight = FontWeight.Bold)
                            Spacer(Modifier.width(6.dp))
                        }
                        Text(label, style = MaterialTheme.typography.labelLarge,
                            fontWeight = if (selected) FontWeight.Bold else FontWeight.Medium)
                    }
                }
            }
            if (side) {
                Row(Modifier.padding(6.dp), verticalAlignment = Alignment.CenterVertically) {
                    Box(Modifier.size(34.dp).background(lime, RoundedCornerShape(10.dp)),
                        contentAlignment = Alignment.Center) {
                        Text("PR", color = charcoal, fontWeight = FontWeight.Black)
                    }
                    if (wide) {
                        Spacer(Modifier.width(8.dp))
                        Text("VisorPR", color = Color.White, fontWeight = FontWeight.Bold)
                    }
                }
            }
            entry("Agenda", "◷", screen == FeedbackScreen.AGENDA) { navigate(FeedbackScreen.AGENDA) }
            entry("Relaciones", "⇄", screen == FeedbackScreen.RELATIONS) { navigate(FeedbackScreen.RELATIONS) }
            if(screen==FeedbackScreen.RELATIONS)
                IconButton(onClick={onImmersive(true)},modifier=Modifier.semantics { contentDescription="Pantalla completa" }) {
                    Text("⛶",color=Color.White)
                }
            val themeAction = if (dark) "Activar modo claro" else "Activar modo oscuro"
            IconButton(onClick = toggleTheme, modifier = Modifier.semantics { contentDescription = themeAction }) {
                Text(if (dark) "☼" else "◐", color = Color.White)
            }
        }
        val navBackground = Modifier.background(Color(0xFF171A16), RoundedCornerShape(18.dp))
        Column(Modifier.fillMaxSize()) {
            if(!side && !immersive) {
                Row(Modifier.fillMaxWidth().then(navBackground),verticalAlignment=Alignment.CenterVertically) { nav() }
            }
            Row(Modifier.weight(1f).fillMaxWidth()) {
                if(side && !immersive) {
                    Column(Modifier.width(if(wide) 180.dp else 120.dp).fillMaxHeight()
                        .then(navBackground).verticalScroll(rememberScrollState())) { nav() }
                }
                Box(Modifier.weight(1f).fillMaxHeight()) {
                    body()
                    if(immersive) Surface(modifier=Modifier.align(Alignment.TopEnd).padding(4.dp),
                        shape=RoundedCornerShape(12.dp),color=MaterialTheme.colorScheme.surface.copy(alpha=.85f)) {
                        IconButton(onClick={onImmersive(false)},modifier=Modifier.semantics { contentDescription="Salir de pantalla completa" }) {
                            Text("⤢",style=MaterialTheme.typography.titleLarge)
                        }
                    }
                }
            }
        }
    }
}
