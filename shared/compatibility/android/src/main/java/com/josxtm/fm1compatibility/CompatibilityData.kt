package com.josxtm.fm1compatibility

import org.json.JSONArray
import org.json.JSONObject
import java.time.Instant
import java.util.UUID

enum class ResultStatus(val wireValue: String, val label: String) {
    PENDING("pending", "Sin probar"), PASS("pass", "Funciona"),
    PARTIAL("partial", "Parcial"), FAIL("fail", "No funciona");

    companion object {
        fun from(value: String) = entries.firstOrNull { it.wireValue == value } ?: PENDING
    }
}

data class Firmware(val id: String, val name: String, val version: String, val family: String, val parent: String)

data class CompatibilityData(
    val catalog: List<Firmware> = emptyList(),
    val screen: List<List<String>> = emptyList(),
    val analizer: List<List<String>> = emptyList(),
) {
    companion object {
        private val headers = mapOf(
            "CATALOGO" to listOf("ID", "Firmware", "Version", "Familia", "Firmware padre"),
            "SCREEN" to listOf("ID prueba", "Fecha", "Firmware ID", "Version", "Build APK", "LCD",
                "Protocolo", "Conexion", "FPS", "Knobs", "Botones", "LEDs", "Observaciones"),
            "ANALIZER" to listOf("ID prueba", "Fecha", "Firmware ID", "Version", "Build APK", "Familia",
                "Firmware padre", "Protocolo", "Estado", "Hallazgos"),
        )

        fun parse(data: JSONObject): CompatibilityData {
            fun rows(table: String): List<List<String>> {
                val expected = headers.getValue(table)
                val input = data.getJSONArray(table)
                require(input.length() > 0 && cells(input.getJSONArray(0)) == expected) { "Cabecera inesperada" }
                return (1 until input.length()).map { index ->
                    cells(input.getJSONArray(index)).also { require(it.size == expected.size) }
                }
            }
            val catalog = rows("CATALOGO").map { row ->
                require(row[0].isNotBlank() && row[1].isNotBlank())
                Firmware(row[0], row[1], row[2], row[3], row[4])
            }
            val screen = rows("SCREEN")
            val analizer = rows("ANALIZER")
            screen.forEach { validateRow("SCREEN", it) }
            analizer.forEach { validateRow("ANALIZER", it) }
            return CompatibilityData(catalog, distinct(screen), distinct(analizer))
        }

        fun cells(row: JSONArray) = List(row.length()) { index ->
            when (val value = row.get(index)) {
                JSONObject.NULL -> ""
                is String, is Number -> value.toString()
                else -> error("Tipo de celda inesperado")
            }
        }

        private fun distinct(rows: List<List<String>>): List<List<String>> {
            val result = linkedMapOf<String, List<String>>()
            for (row in rows) {
                val previous = result.putIfAbsent(row[0], row)
                require(previous == null || previous == row) { "UUID duplicado con contenido distinto" }
            }
            return result.values.toList()
        }

        fun validateRow(source: String, row: List<String>) {
            require(source == "SCREEN" || source == "ANALIZER")
            require(row.size == if (source == "SCREEN") 13 else 10)
            require(UUID.fromString(row[0]).toString() == row[0])
            Instant.parse(row[1])
            require(row[2].isNotBlank() && row[3].isNotBlank() && (row[4].toIntOrNull() ?: 0) > 0)
            require(row.all { it.length <= 4_000 && !it.trimStart().startsWith('=') })
            if (source == "SCREEN") {
                val statuses = ResultStatus.entries.map { it.wireValue }
                require(row[5] in statuses)
                require(row[8].isEmpty() || row[8].toDoubleOrNull()?.let { it.isFinite() && it >= 0 } == true)
                require(row.subList(9, 12).all { it.isEmpty() || it in statuses })
            }
        }
    }
}
