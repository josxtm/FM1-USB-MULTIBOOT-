// SPDX-License-Identifier: GPL-3.0-only
package com.josxtm.fm1analizer

import com.josxtm.fm1screen.protocol.MirrorPackets
import java.text.Normalizer
import java.util.Locale

data class UsbEvidence(val vendor: Int, val product: Int, val productName: String, val manufacturer: String) {
    fun atlatlCandidate(): Boolean {
        fun normalize(s: String) = Normalizer.normalize(s, Normalizer.Form.NFD)
            .replace(Regex("\\p{M}+"), "").uppercase(Locale.ROOT)
            .replace(Regex("[^A-Z0-9]+"), " ").trim()
        val named = normalize(productName)
        val maker = normalize(manufacturer)
        return vendor == 0x1209 && product == 1 &&
            ((named == "FELUCCA" && maker in setOf("", "HEGELTON INSTRUMENTS")) || named == "HEGELTON INSTRUMENTS FELUCCA")
    }
}

enum class Request { INFO, START, RENEW, FULL, SOUND }

/** Session-local policy. No catalogue field, file or user string becomes a TX message. */
class QueryGate {
    private var candidate = false
    private var lastTx = Long.MIN_VALUE / 2
    private var probeAt: Long? = null
    private var deadline: Long? = null
    var recognized = false
        private set

    fun bind(evidence: UsbEvidence?) {
        candidate = evidence?.atlatlCandidate() == true
        lastTx = Long.MIN_VALUE / 2
        probeAt = null
        deadline = null
        recognized = false
    }

    fun observe(bytes: ByteArray, now: Long) {
        val at = probeAt ?: return
        if (now - at in 0..3000 && MirrorPackets.feluccaName(bytes)?.trim()?.uppercase(Locale.ROOT) == "FELUCCA V1.2.5") {
            recognized = true
        }
    }

    fun remaining(now: Long) = deadline?.minus(now)?.coerceAtLeast(0) ?: 0

    fun active(now: Long) = remaining(now) > 0

    fun stop() {
        deadline = null
        probeAt = null
        recognized = false
    }

    private fun query(family: Int, command: Int) =
        byteArrayOf(0xF0.toByte(), 0x7D, 0x46, family.toByte(), command.toByte(), 0xF7.toByte())

    fun issue(request: Request, now: Long, approved: Boolean = false): ByteArray? {
        if (!candidate || now - lastTx < 900) return null
        val data = when (request) {
            Request.INFO -> {
                if (!approved || active(now) || probeAt?.let { now - it < 5000 } == true) return null
                recognized = false
                probeAt = now
                query(0x4C, 1)
            }
            Request.START -> {
                if (!approved || !recognized || active(now)) return null
                deadline = now + 90_000
                query(0x53, 1)
            }
            Request.RENEW -> if (active(now)) query(0x53, 0) else return null
            Request.FULL -> if (approved && active(now)) query(0x53, 1) else return null
            Request.SOUND -> if (approved && recognized) query(0x53, 2) else return null
        }
        lastTx = now
        return data
    }
}
