// SPDX-License-Identifier: GPL-3.0-only
package com.josxtm.fm1analizer

import org.json.JSONObject

data class GuideStep(val key: String, val instruction: String, val millis: Long = 4500, val observableOnly: Boolean = false)
object Guide {
    private val buttons = listOf("FX","SEL","ENV","LFO","EDIT","GLO","HOME","SAVE","ARP","SEQ","PLAY","REC")
    val notes = List(27) {
        val n = 53 + it
        val names = listOf("C","C♯","D","D♯","E","F","F♯","G","G♯","A","A♯","B")
        "${names[n % 12]}${n / 12 - 1}"
    }

    fun steps(extensive: Boolean): List<GuideStep> = buildList {
        add(GuideStep("baseline", "Mantén el FM-1 en reposo. Si hay un secuenciador activo, anótalo.", 8000))
        val knobs = if (extensive) 1..8 else 1..2
        for (knob in knobs) {
            add(GuideStep("K$knob →", "Gira KNOB $knob varios pasos a la derecha y vuelve al reposo."))
            add(GuideStep("K$knob ←", "Gira KNOB $knob varios pasos a la izquierda y vuelve al reposo."))
        }
        for (button in if (extensive) buttons else listOf("ENV","LFO")) {
            val restricted = button in setOf("SAVE","REC","SEL","GLO")
            add(GuideStep(button, if (restricted) "Observa $button y anota un estado visible. No lo pulses durante esta prueba."
                else "Pulsa y suelta $button solo si la acción breve es segura en esta versión. Omite si tienes dudas.",
                observableOnly = restricted))
        }
        val indices = if (extensive) notes.indices.toList() else listOf(0, 7, 14, 26)
        for (i in indices) add(GuideStep("KEY-${notes[i]}",
            "Con el secuenciador detenido si es posible, pulsa y suelta ${notes[i]}. El origen físico requiere observación."))
        add(GuideStep("LED", "Observa un LED. Confirma color, intensidad o parpadeo visualmente.", 6000, true))
        if (extensive) add(GuideStep("KEY-SEQ", "Con el secuenciador activo si es seguro, repite una tecla observada y registra la diferencia.", 7000))
    }
}

data class Trial(val key: String, val startNanos: Long, val endNanos: Long, val evidence: IntervalEvidence, val confirmation: String) {
    fun json() = JSONObject().put("control", key).put("startNs", startNanos).put("endNs", endNanos)
        .put("elapsedMs", evidence.elapsedMs).put("discontinuous", evidence.missing)
        .put("observations", JSONObject(evidence.events)).put("userConfirmation", confirmation)
}
