package com.josxtm.visorpr.adapters.fm1

import java.time.Instant
import org.json.JSONArray
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config

@RunWith(RobolectricTestRunner::class)
@Config(sdk=[35])
class Fm1TelemetryReaderTest {
    private val commit = "b8e850e0f6bfbc0cbde158efb446a4718413801c"
    private val now = Instant.parse("2026-12-01T04:14:00Z")
    private fun docs(resource: String = "fm1/observed-snapshot.json", revision: String = commit): List<Fm1Document> {
        val raw = checkNotNull(javaClass.classLoader?.getResourceAsStream(resource)).bufferedReader().use { it.readText() }
        val array = JSONArray(raw)
        return (0 until array.length()).map {
            val row = array.getJSONObject(it)
            Fm1Document(revision,row.getString("path"),row.getString("sourceBlob"),row.getJSONObject("body").toString())
        }
    }
    @Test fun historicalPublicRecordsParsed() {
        val result = Fm1TelemetryReader.read(commit,docs(),now)
        assertEquals(16,result.graph.nodes.size)
        assertEquals(23,result.graph.edges.size)
        assertEquals(13,result.graph.events.size)
        assertEquals("proposed",result.declaredTopologyStatus)
        assertTrue(result.unavailableProducers.isEmpty())
        assertTrue(result.graph.newEventsSince(null).isEmpty())
    }
    @Test fun coverageDistinguishesZeroFromMissingAndSeparatesMapProtocol() {
        val result = Fm1TelemetryReader.read(commit,docs(),now)
        assertEquals("FM1 AUTO-RESOLVE GOD MODE v1.0",result.mapProtocol)
        assertEquals(5,result.producerCoverage.size)
        assertEquals(13,result.producerCoverage.sumOf { it.eventCount ?: 0 })
        assertEquals(0,result.producerCoverage.single { it.producer=="wifi" }.eventCount)
        val missing = Fm1TelemetryReader.read(commit,docs().filterNot { it.path.endsWith("status/wifi.json") },now)
        assertNull(missing.producerCoverage.single { it.producer=="wifi" }.eventCount)
        assertNull(missing.producerCoverage.single { it.producer=="wifi" }.blob)
    }
    @Test fun missingHistoricalPilotIsNotZeroRecords() {
        val result = Fm1TelemetryReader.read(commit,docs().filterNot { it.path.contains("god-mode-events") },now)
        assertNull(result.producerCoverage.single { it.producer=="analyzer (piloto)" }.eventCount)
        assertEquals(11,result.graph.events.size)
    }
    @Test fun observedLaterRevisionDoesNotReplayHistoricalEvents() {
        val revision = "6d110b2251fe0b881819afd72c2a7338be4d18ec"
        val earlier = Fm1TelemetryReader.read(commit,docs(),now)
        val later = Fm1TelemetryReader.read(revision,docs("fm1/observed-2026-12-02.json",revision),
            Instant.parse("2026-12-02T08:36:00Z"))
        assertEquals(earlier.graph.events.associateBy { it.id },later.graph.events.associateBy { it.id })
        assertTrue(later.graph.newEventsSince(earlier.graph).isEmpty())
    }
    @Test fun orderRecipientsRemainIndependent() {
        val graph = Fm1TelemetryReader.read(commit,docs(),now).graph
        assertEquals(1,graph.packetEdges("AR-CHECK-002:practice").size)
        assertEquals(1,graph.packetEdges("AR-CHECK-002:analyzer").size)
        assertTrue(graph.packetEdges("AR-CHECK-002:wifi").isEmpty())
    }
    @Test fun absentProducerIsUnknownNotSuccess() {
        val result = Fm1TelemetryReader.read(commit,docs().filterNot { it.path.endsWith("status/wifi.json") },now)
        assertEquals(setOf("wifi"),result.unavailableProducers)
    }
    @Test(expected=IllegalArgumentException::class) fun mixedRevisionRejected() {
        val all = docs()
        Fm1TelemetryReader.read(commit,all.dropLast(1)+all.last().copy(commit="a".repeat(40)),now)
    }
}
