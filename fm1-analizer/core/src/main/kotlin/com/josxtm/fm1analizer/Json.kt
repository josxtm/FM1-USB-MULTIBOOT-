// SPDX-License-Identifier: GPL-3.0-only
package com.josxtm.fm1analizer

import org.json.JSONArray
import org.json.JSONObject

private fun String.checkDepth() {
    var level = 0
    var quote: Char? = null
    var escaped = false
    for (c in this) {
        if (quote != null) {
            if (escaped) escaped = false
            else if (c == '\\') escaped = true
            else if (c == quote) quote = null
        } else when (c) {
            '"', '\'' -> quote = c
            '[', '{' -> require(++level <= 32) { "JSON demasiado anidado" }
            ']', '}' -> require(--level >= 0) { "Cierre JSON inválido" }
        }
    }
    require(level == 0 && quote == null) { "JSON incompleto" }
}

fun boundedObject(value: String): JSONObject {
    value.checkDepth()
    return JSONObject(value)
}

fun boundedArray(value: String): JSONArray {
    value.checkDepth()
    return JSONArray(value)
}
