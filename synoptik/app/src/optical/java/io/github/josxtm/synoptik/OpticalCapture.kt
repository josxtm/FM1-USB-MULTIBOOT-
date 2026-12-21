package io.github.josxtm.synoptik

import android.graphics.Bitmap
import android.os.SystemClock
import android.util.AtomicFile
import org.opencv.android.OpenCVLoader
import org.opencv.android.Utils
import org.opencv.core.Core
import org.opencv.core.CvType
import org.opencv.core.Mat
import org.opencv.core.MatOfPoint
import org.opencv.core.Scalar
import org.opencv.imgproc.Imgproc
import synoptik.contract.*
import synoptik.engine.OpticalEngine
import synoptik.engine.OpticalProfile
import java.io.File
import java.util.UUID

internal val opticalFactory: ((String, File) -> OpticalSession)? = ::OpticalCapture

// Owned by one serial USB collector. Never persist tracks or camera frames.
internal class OpticalCapture(private val source: String, directory: File) : OpticalSession {
    private var session = ActiveSession(source, UUID.randomUUID().toString(), SourceKind.USB_UVC)
    private val file = AtomicFile(File(directory, UUID.nameUUIDFromBytes(source.toByteArray()).toString()))
    private var engine: OpticalEngine? = null
    private val identities = IdentityGuard()
    private var scanning = true

    private fun learn(action: OpticalAction.Learn) {
        val region = action.region
        require(!region.mirrorX && !region.mirrorY)
        val points = region.corners.indices.sortedBy { region.outputCornerIndices()[it] }.map {
            val p = region.corners[it]
            synoptik.contract.Point(p.x.toDouble(), p.y.toDouble())
        }
        val quad = Quad(points[0], points[1], points[2], points[3])
        val profile = OpticalProfile("studio", region.aspect.width, region.aspect.height)
        val image = Mat()
        val mask = Mat()
        val polygon = MatOfPoint()
        try {
            Utils.bitmapToMat(action.image, image)
            mask.create(image.size(), CvType.CV_8U)
            mask.setTo(Scalar(0.0))
            val cx = points.sumOf { it.x } / 4
            val cy = points.sumOf { it.y } / 4
            polygon.fromList(points.map {
                org.opencv.core.Point((cx + 2.5 * (it.x - cx)) * (image.cols() - 1),
                    (cy + 2.5 * (it.y - cy)) * (image.rows() - 1))
            })
            Imgproc.fillConvexPoly(mask, polygon, Scalar(255.0))
            OpticalEngine(session, image, quad, housingMask = mask, profile = profile).use {
                val bytes = it.exportReference()
                val stream = file.startWrite()
                try {
                    stream.write(bytes)
                    file.finishWrite(stream)
                } catch (failure: Exception) {
                    file.failWrite(stream)
                    throw failure
                }
            }
        } finally {
            polygon.release()
            mask.release()
            image.release()
        }
    }

    override fun process(input: UsbImage, regions: List<ManualRegion>, action: OpticalAction?): OpticalOutput {
        if (engine == null || action is OpticalAction.Learn || action == OpticalAction.Scan) {
            close()
            check(OpenCVLoader.initLocal())
            Core.setNumThreads(2)
            if (action is OpticalAction.Learn) learn(action)
            engine = OpticalEngine.restore(session, file.readFully())
            scanning = true
        }
        val active = checkNotNull(engine)
        val image = Mat()
        try {
            Utils.bitmapToMat(input.image, image)
            val meta = FrameMeta(session.sourceId, session.sessionId, input.stamp.sequence, input.received * 1_000_000,
                ClockOrigin.HOST_RECEIPT, session.kind, image.cols(), image.rows())
            active.process(image, meta, scan = scanning).use { result ->
                if (scanning) {
                    if (action is OpticalAction.Assign) {
                        val selection = resolve(action.targets, result.candidates)
                        if (selection != null) {
                            active.confirm(selection)
                            identities.confirm(selection.keys, input.received)
                            scanning = false
                            return OpticalOutput(label = "Identidad confirmada")
                        }
                    }
                    return OpticalOutput(choices = result.candidates, label =
                        if (action is OpticalAction.Assign) "Posición cambiante · confirma de nuevo"
                        else "Escáner · ${result.candidates.size} detectadas")
                }
                val revoked = identities.observe(input.received,
                    result.panels.mapValues { it.value.diagnostics.quad }, result.needsConfirmation)
                val panels = regions.map { region ->
                    val panel = result.panels[region.id]
                    val hidden = region.id in revoked
                    val pixels = if (hidden) null else panel?.pixelsAt(session, SystemClock.elapsedRealtimeNanos())
                    val copy = pixels?.let {
                        Bitmap.createBitmap(it.cols(), it.rows(), Bitmap.Config.ARGB_8888).also { out ->
                            Utils.matToBitmap(it, out)
                        }
                    }
                    Rectified(region, copy,
                        if (hidden) "Reconfirmar ${region.id}" else panel?.diagnostics?.issue?.name ?: "Sin confirmar",
                        active.profile.width.toFloat() / active.profile.height,
                        panel?.observation?.frame?.hostTimeNs?.div(1_000_000L))
                }
                return OpticalOutput(panels, label = if (revoked.isEmpty()) "Seguimiento"
                    else "Identidad dudosa · volver a escanear")
            }
        } finally {
            image.release()
        }
    }

    override fun close() {
        if (engine != null) session = ActiveSession(source, UUID.randomUUID().toString(), SourceKind.USB_UVC)
        engine?.close()
        engine = null
    }
}
