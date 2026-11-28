// SPDX-License-Identifier: GPL-3.0-only
package com.josxtm.fm1analizer

/** Milliseconds on the caller's monotonic clock, independent of clock time and UI refresh. */
class DiscoverySession {
    enum class Stage {
        IDLE, IDENTIFYING, START_PENDING, WAITING_LCD, PARTIAL, STREAMING, RECOVERING,
        IDENTITY_TIMEOUT, LCD_TIMEOUT, RECOVERED, EXPIRED, CANCELLED, PORT_ERROR, RECOVERY_LOST
    }

    var stage = Stage.IDLE
        private set
    var recoveryUsed = false
        private set
    private var next = 0L
    private var fullAtStart = 0L
    private var patchesAtStart = 0L
    private var expectedGap = 0L

    fun reset() {
        stage = Stage.IDLE
        recoveryUsed = false
        next = 0
    }

    fun identifiedQuerySent(now: Long) {
        stage = Stage.IDENTIFYING
        recoveryUsed = false
        next = now + 3000
    }

    fun cancelled() { stage = Stage.CANCELLED }
    fun failed() { stage = Stage.PORT_ERROR }

    fun sent(action: Request, now: Long, lcd: LcdStatus, gaps: Long) {
        when (action) {
            Request.START -> {
                fullAtStart = lcd.complete
                patchesAtStart = lcd.patches
                expectedGap = gaps
                stage = Stage.WAITING_LCD
                next = now + 4000
            }
            Request.FULL -> {
                recoveryUsed = true
                fullAtStart = lcd.complete
                stage = Stage.RECOVERING
                next = now + 4000
            }
            else -> Unit
        }
    }

    fun poll(now: Long, recognized: Boolean, active: Boolean, lcd: LcdStatus, gaps: Long): Request? {
        when (stage) {
            Stage.IDENTIFYING -> {
                if (recognized) stage = Stage.START_PENDING
                else if (now > next) stage = Stage.IDENTITY_TIMEOUT
            }
            Stage.START_PENDING -> if (now > next + 1500) stage = Stage.PORT_ERROR else return Request.START
            Stage.WAITING_LCD, Stage.PARTIAL -> when {
                !active -> stage = Stage.EXPIRED
                lcd.complete > fullAtStart -> stage = Stage.STREAMING
                (gaps > expectedGap || now >= next) && !recoveryUsed -> return Request.FULL
                lcd.patches > patchesAtStart -> stage = Stage.PARTIAL
            }
            Stage.STREAMING -> when {
                !active -> stage = Stage.EXPIRED
                gaps > expectedGap && !recoveryUsed -> return Request.FULL
            }
            Stage.RECOVERING -> when {
                !active -> stage = Stage.EXPIRED
                lcd.complete > fullAtStart -> { expectedGap = gaps; stage = Stage.RECOVERED }
                now >= next -> stage = Stage.LCD_TIMEOUT
            }
            Stage.RECOVERED -> when {
                !active -> stage = Stage.EXPIRED
                gaps > expectedGap -> stage = Stage.RECOVERY_LOST
            }
            else -> Unit
        }
        return null
    }
}

enum class Finding(val label: String) {
    DEVICE_MISSING("Dispositivo no detectado"),
    TRANSPORT_MISSING("Puerto MIDI sin abrir"),
    FIRMWARE_UNKNOWN("Identidad de firmware pendiente"),
    PROTOCOL_UNKNOWN("Protocolo gráfico sin identificar"),
    UNSOLICITED("Escucha pasiva · la pantalla puede requerir activación"),
    UNKNOWN_MESSAGES("SysEx recibido sin decodificador gráfico confirmado"),
    IDENTITY_TIMEOUT("La consulta INFO no confirmó esta versión"),
    LCD_TIMEOUT("Sin cobertura completa tras la solicitud y la recuperación"),
    DECODE_ERROR("Paquetes gráficos rechazados"),
    INCOMPLETE("Framebuffer incompleto"),
    DISCONTINUITY("Discontinuidad registrada"),
    RESTORED("Se recuperó la cobertura LCD"),
    RECOVERY_LOST("Nueva discontinuidad tras la recuperación; no se repetirá la solicitud automáticamente"),
    FRAME_OBSERVED("Cuadro LCD reconstruido"),
}

fun findings(
    devicePresent: Boolean,
    capturing: Boolean,
    offline: Boolean,
    identity: String?,
    sysex: Long,
    gaps: Long,
    lcd: LcdStatus,
    stage: DiscoverySession.Stage,
): List<Finding> = buildList {
    if (!offline && !devicePresent) add(Finding.DEVICE_MISSING)
    if (!offline && devicePresent && !capturing) add(Finding.TRANSPORT_MISSING)
    if (capturing || offline) {
        if (identity == null) add(Finding.FIRMWARE_UNKNOWN)
        if (lcd.wire == null) {
            add(Finding.PROTOCOL_UNKNOWN)
            if (sysex > 0) add(Finding.UNKNOWN_MESSAGES)
            else if (stage == DiscoverySession.Stage.IDLE && !offline) add(Finding.UNSOLICITED)
        }
        if (stage == DiscoverySession.Stage.IDENTITY_TIMEOUT) add(Finding.IDENTITY_TIMEOUT)
        if (stage == DiscoverySession.Stage.LCD_TIMEOUT) add(Finding.LCD_TIMEOUT)
        if (lcd.malformed > 0) add(Finding.DECODE_ERROR)
        if (gaps > 0 || lcd.sequenceMissing > 0) add(Finding.DISCONTINUITY)
        if (lcd.wire != null && lcd.coverage < 57_600) add(Finding.INCOMPLETE)
        if (stage == DiscoverySession.Stage.RECOVERED) add(Finding.RESTORED)
        if (stage == DiscoverySession.Stage.RECOVERY_LOST) add(Finding.RECOVERY_LOST)
        if (lcd.coverage == 57_600) add(Finding.FRAME_OBSERVED)
    }
}
