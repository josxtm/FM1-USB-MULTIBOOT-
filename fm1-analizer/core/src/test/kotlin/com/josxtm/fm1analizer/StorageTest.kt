// SPDX-License-Identifier: GPL-3.0-only
package com.josxtm.fm1analizer

import com.josxtm.fm1screen.protocol.Wire
import org.junit.Assert.*
import org.junit.Rule
import org.junit.Test
import org.junit.rules.TemporaryFolder
import java.io.ByteArrayOutputStream
import java.io.File
import java.util.zip.ZipEntry
import java.util.zip.ZipInputStream
import java.util.zip.ZipOutputStream

class StorageTest {
    @get:Rule val files = TemporaryFolder()

    private fun example(termination: String? = null): File {
        val dir = files.newFolder()
        val meta = SessionMeta.start("Atlatl sintético", "USB MIDI", "FIXTURE", 0).copy(origin = "sintético").json()
        if (termination != null) meta.put("termination", termination)
        dir.resolve("SESSION.json").writeText(meta.toString())
        JournalWriter(dir.resolve("MIDI-RAW.bin")).use { writer ->
            assertTrue(writer.append(Record(Direction.RX, 10, row(2))))
            assertTrue(writer.append(Record(Direction.GAP, 11, "pérdida fabricada".toByteArray())))
            assertTrue(writer.append(Record(Direction.RX, 12, row(3, 0x07e0))))
        }
        return dir
    }

    private fun zip(vararg entries: Pair<String, ByteArray>): ByteArray {
        val store = ByteArrayOutputStream()
        ZipOutputStream(store).use { out ->
            for ((name, data) in entries) {
                out.putNextEntry(ZipEntry(name))
                out.write(data)
                out.closeEntry()
            }
        }
        return store.toByteArray()
    }

    private fun contents(bytes: ByteArray): Map<String, ByteArray> = ZipInputStream(bytes.inputStream()).use { stream ->
        buildMap {
            while (true) put(stream.nextEntry?.name ?: break, stream.readBytes())
        }
    }

    @Test fun fullArchiveRoundTripsWithTruthfulOriginAndDiscontinuity() {
        val source = example("límite simulado")
        val out = ByteArrayOutputStream()
        SessionArchive.export(source, out, false)
        val archive = contents(out.toByteArray())
        assertTrue(archive.getValue("REPORT.md").decodeToString().contains("límite simulado"))
        assertTrue(archive.getValue("MIDI-EVENTS.csv").decodeToString().contains("USBMIDI,0,SYSEX"))
        assertTrue(archive.containsKey("SYSEX.jsonl"))
        val imports = files.newFolder()
        val restored = SessionArchive.import(out.toByteArray().inputStream(), imports)
        assertArrayEquals(source.resolve("MIDI-RAW.bin").readBytes(), restored.resolve("MIDI-RAW.bin").readBytes())
        val saved = boundedObject(restored.resolve("SESSION.json").readText())
        assertTrue(saved.getString("origin").contains("sintético"))
        assertEquals("límite simulado", saved.getString("termination"))
        val a = Analyzer()
        Journal.read(restored.resolve("MIDI-RAW.bin"), a::feed)
        assertEquals(1L, a.sourceGaps)
        assertEquals(0xff00ff00.toInt(), a.pixels()[720])
    }

    @Test fun reducedReportOmitsRawTrafficButKeepsInterpretation() {
        val out = ByteArrayOutputStream()
        SessionArchive.export(example(), out, true)
        val found = contents(out.toByteArray())
        assertFalse(found.containsKey("MIDI-RAW.bin"))
        assertFalse(found.containsKey("SYSEX.jsonl"))
        assertTrue(found.keys.containsAll(listOf("REPORT.md", "REPORT.html", "COMPATIBILITY.json", "SHA256SUMS.txt")))
        assertFalse(boundedObject(found.getValue("SESSION.json").decodeToString()).getBoolean("hasRaw"))
    }

    @Test fun importRefusesUnsafeZipPathsAndTampering() {
        val dir = files.newFolder()
        assertThrows(IllegalArgumentException::class.java) {
            SessionArchive.import(zip("../escape" to bytes(1)).inputStream(), dir)
        }
        assertFalse(dir.parentFile.resolve("escape").exists())
        val out = ByteArrayOutputStream()
        SessionArchive.export(example(), out, false)
        val changed = contents(out.toByteArray()).toMutableMap()
        changed["MIDI-RAW.bin"] = bytes(9)
        assertThrows(IllegalArgumentException::class.java) {
            SessionArchive.import(zip(*changed.toList().toTypedArray()).inputStream(), dir)
        }
        assertTrue(dir.listFiles().orEmpty().isEmpty())
    }

    @Test fun limitAndCorruptJournalNeverYieldPartialRecord() {
        val raw = files.newFile()
        JournalWriter(raw, 19).use {
            assertTrue(it.append(Record(Direction.RX, 5, bytes(0x90, 1, 2))))
            assertFalse(it.append(Record(Direction.RX, 10, bytes(0xF8))))
        }
        var seen = 0
        Journal.read(raw) { seen++ }
        assertEquals(1, seen)
        raw.appendBytes(bytes(0, 4))
        assertThrows(java.io.EOFException::class.java) { Journal.read(raw) {} }
    }

    @Test fun firmwareInspectionHandlesHexZipHashAndOversize() {
        val binary = files.newFile()
        binary.writeBytes("FM1 firmware MIDI\u0000JieLi AC791N".toByteArray())
        val first = FirmwareInspector.inspect("sample.bin", binary)
        assertTrue(first.strings.contains("FM1 firmware MIDI"))
        assertEquals(64, first.hash.length)
        assertTrue(first.compare(FirmwareInspector.inspect("same.fw", binary)).startsWith("Duplicado"))
        binary.writeText(":00000001FF\n\n")
        assertTrue(FirmwareInspector.inspect("legit.hex", binary).format.startsWith("Intel HEX"))
        binary.appendText("bad\n")
        assertThrows(IllegalArgumentException::class.java) { FirmwareInspector.inspect("bad.hex", binary) }
        binary.writeBytes(zip("valid/firmware.bin" to bytes(1, 2)))
        assertEquals(listOf("valid/firmware.bin · 2 B"), FirmwareInspector.inspect("sample.zip", binary).entries)
        binary.writeBytes(zip("unsafe/../firmware.bin" to bytes(3)))
        assertThrows(IllegalArgumentException::class.java) { FirmwareInspector.inspect("sample.zip", binary) }
        assertThrows(IllegalArgumentException::class.java) {
            copyBounded(ByteArray(400).inputStream(), ByteArrayOutputStream(), 399)
        }
    }

    @Test fun importsCatalogAndDeduplicatesPreservingExistingEvidence() {
        val existing = Catalog.read("id,name,version,evidence\natlatl,Atlatl,1.2.5,física 027\n")
        val incoming = Catalog.read("id,name,version,evidence\natlatl,Atlatl,1.2.5,hipótesis\natlatl,Atlatl,1.3,nuevo\n")
        val mixed = Catalog.merge(existing, incoming)
        assertEquals(2, mixed.size)
        assertEquals("física 027", mixed.first { it.version == "1.2.5" }.evidence)
        assertEquals(mixed, Catalog.read(Catalog.json(mixed)))
        assertThrows(IllegalArgumentException::class.java) { Catalog.read("[".repeat(1000) + "]".repeat(1000)) }
        assertEquals("valor [ legítimo", boundedObject("""{"a":"valor [ legítimo"}""").getString("a"))
    }

    @Test fun profileIsExperimentalAndContainsNoActivationOrMapping() {
        val o = screenProfile(null, Wire.BIG1, null, "sintético")
        assertEquals("BIG1", o.getString("protocol"))
        assertEquals(27, o.getJSONArray("pads").length())
        assertEquals(14, o.getJSONArray("buttons").length())
        assertEquals(0, o.getJSONArray("deviceNames").length())
        assertEquals("desconocida", o.getString("version"))
        assertTrue(o.getString("evidence").startsWith("Experimental"))
        assertFalse(o.has("commands"))
        assertFalse(o.has("noteMap"))
    }

    @Test fun guideHasEightKnobsAndTwentySevenKeysAndRiskyButtonsAreReadOnly() {
        val steps = Guide.steps(true)
        assertEquals(16, steps.count { it.key.matches(Regex("K[1-8] .")) })
        assertEquals(27, steps.count { it.key.startsWith("KEY-") && it.key != "KEY-SEQ" })
        assertTrue(steps.filter { it.instruction.contains("SAVE") }.all { it.observableOnly })
    }
}
