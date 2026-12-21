package io.github.josxtm.synoptik

import android.content.Context
import androidx.compose.runtime.saveable.Saver
import org.json.JSONArray
import org.json.JSONObject

internal class RegionStore(context: Context) {
    private val preferences = context.getSharedPreferences("studio", Context.MODE_PRIVATE)

    fun load(source: String?): List<ManualRegion> {
        val serialized = preferences.getString(key(source), null) ?: return defaultRegions(source == null)
        return decode(source, serialized, validate = true)
    }

    fun save(source: String?, regions: List<ManualRegion>): Boolean =
        preferences.edit().putString(key(source), encode(source, regions)).commit()

    private fun key(source: String?) = when {
        source == null -> "demo-v1"
        source.startsWith("usb:") -> "usb-v1-$source"
        else -> "local-v1"
    }

    companion object {
        fun saver(source: String?) = Saver<List<ManualRegion>, String>(
            save = { encode(source, it) },
            restore = { decode(source, it, validate = false) },
        )

        private fun decode(source: String?, serialized: String, validate: Boolean): List<ManualRegion> {
            val defaults = defaultRegions(source == null)
            return runCatching {
                val document = JSONObject(serialized)
                if (document.getInt("version") != 1 || document.optString("source") != source.orEmpty()) {
                    return defaults
                }
                val regions = document.getJSONArray("regions")
                defaults.map { fallback ->
                    runCatching {
                        val record = (0 until regions.length()).map(regions::getJSONObject)
                            .single { it.getString("id") == fallback.id }
                        val corners = record.getJSONArray("corners")
                        require(corners.length() == 4)
                        val points = (0 until 4).map { index ->
                            val xy = corners.getJSONArray(index)
                            Point(xy.getDouble(0).toFloat(), xy.getDouble(1).toFloat())
                        }
                        val region = ManualRegion(fallback.id, PanelAspect.valueOf(record.getString("aspect")), points,
                            record.optInt("turns", 0), record.optBoolean("mirrorX", false), record.optBoolean("mirrorY", false))
                        require(points.all { it.inFrame() } && (!validate || region.isValid(4096, 4096)))
                        region
                    }.getOrDefault(fallback)
                }
            }.getOrDefault(defaults)
        }

        private fun encode(source: String?, regions: List<ManualRegion>): String {
            val records = JSONArray()
            regions.forEach { region ->
                val corners = JSONArray()
                region.corners.forEach { corners.put(JSONArray().put(it.x.toDouble()).put(it.y.toDouble())) }
                records.put(JSONObject().put("id", region.id).put("aspect", region.aspect.name).put("corners", corners).put("turns", region.turns)
                    .put("mirrorX", region.mirrorX).put("mirrorY", region.mirrorY))
            }
            return JSONObject().put("version", 1).put("source", source.orEmpty()).put("regions", records).toString()
        }
    }
}
