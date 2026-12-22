package io.github.josxtm.synoptik

import com.serenegiant.usb.UVCControl
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.Column
import androidx.compose.material3.FilterChip
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.*
import androidx.compose.ui.unit.dp

internal data class CameraControls(val auto: Boolean? = null, val focus: Int? = null,
    val focusMin: Int = 0, val focusMax: Int = 0, val exposureAuto: Boolean? = null,
    val message: String = "")
internal sealed interface CameraCommand {
    data class Autofocus(val enabled: Boolean): CameraCommand
    data class FocusStep(val direction: Int): CameraCommand
    data class ExposureAuto(val enabled: Boolean): CameraCommand
}
internal fun readCameraControls(control: UVCControl?): CameraControls = runCatching {
    if (control == null) return CameraControls(message="Controles UVC no disponibles")
    val auto = if (control.isFocusAutoEnable()) control.getFocusAuto() else null
    val range = if (control.isFocusAbsoluteEnable()) control.updateFocusAbsoluteLimit() else null
    val valid = range != null && range.size >= 2 && range[0] < range[1]
    val focus = if (valid) control.getFocusAbsolute().takeIf { it in range!![0]..range[1] } else null
    val exposure = if (control.isAutoExposureModeEnable() && control.isExposureTimeAbsoluteEnable())
        control.isExposureTimeAuto() else null
    CameraControls(auto, focus, if (valid) range!![0] else 0, if (valid) range!![1] else 0, exposure)
}.getOrElse { CameraControls(message="No se pudieron leer controles UVC") }

internal fun applyCameraCommand(control: UVCControl?, command: CameraCommand): CameraControls {
    val before = readCameraControls(control)
    if (control == null) return before
    return runCatching {
        when(command) {
            is CameraCommand.Autofocus -> {
                require(before.auto != null)
                control.setFocusAuto(command.enabled)
                // No reset or arbitrary focus value on lock.
            }
            is CameraCommand.FocusStep -> {
                require(before.auto == false || before.auto == null)
                val old = requireNotNull(before.focus)
                val step = ((before.focusMax.toLong() - before.focusMin) / 50).coerceAtLeast(1)
                control.setFocusAbsolute((old + step * command.direction).coerceIn(before.focusMin.toLong(), before.focusMax.toLong()).toInt())
            }
            is CameraCommand.ExposureAuto -> {
                require(before.exposureAuto != null)
                val time = control.getExposureTimeAbsolute()
                control.setExposureTimeAuto(command.enabled)
                if (!command.enabled && !control.isExposureTimeAuto() && time > 0) control.setExposureTimeAbsolute(time)
            }
        }
        val after = readCameraControls(control)
        val accepted = when(command) {
            is CameraCommand.Autofocus -> after.auto == command.enabled
            is CameraCommand.FocusStep -> after.focus != null && after.focus != before.focus
            is CameraCommand.ExposureAuto -> after.exposureAuto == command.enabled
        }
        after.copy(message=if (accepted) "Control leído por UVC" else "Sin confirmación del cambio")
    }.getOrElse { readCameraControls(control).copy(message="Control no disponible o rechazado") }
}

@Composable
internal fun CameraSettings(state: CameraControls, send: (CameraCommand) -> Unit) {
    var expanded by remember { mutableStateOf(false) }
    Column(verticalArrangement = Arrangement.spacedBy(0.dp)) {
        FlowRow(horizontalArrangement = Arrangement.spacedBy(2.dp)) {
            FilterChip(expanded, onClick = { expanded = !expanded }, label = { Text("Cámara") })
            if (state.auto != null) FilterChip(!state.auto, onClick = { send(CameraCommand.Autofocus(!state.auto)) },
                label = { Text(if (state.auto) "AF · bloquear" else "AF · reactivar") })
            else Text("AF no anunciado")
        }
        if (expanded) {
            FlowRow(horizontalArrangement = Arrangement.spacedBy(2.dp)) {
                if (state.focus != null && state.auto != true) {
                    TextButton(onClick = { send(CameraCommand.FocusStep(-1)) }) { Text("Foco −") }
                    Text("${state.focus}")
                    TextButton(onClick = { send(CameraCommand.FocusStep(1)) }) { Text("Foco +") }
                }
                if (state.exposureAuto != null) FilterChip(!state.exposureAuto,
                    onClick = { send(CameraCommand.ExposureAuto(!state.exposureAuto)) },
                    label = { Text(if (state.exposureAuto) "Exposición auto" else "Exposición fija") })
            }
            if (state.message.isNotBlank()) Text(state.message)
        }
    }
}
