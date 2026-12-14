package synoptik.engine

import org.opencv.core.*
import org.opencv.imgproc.Imgproc
import kotlin.random.Random

internal const val W = 912
internal const val H = 408
internal val lcd = listOf(Point(124.0,74.0), Point(235.0,74.0), Point(235.0,185.0), Point(124.0,185.0))
internal val calibration = lcd.normalized(360, 260)
private val outline = listOf(Point(), Point(359.0,0.0), Point(359.0,259.0), Point(0.0,259.0))

// Generated geometry only, no images or firmware of an actual instrument.
internal fun housing(seed: Int = 31): Mat {
    val result = Mat(260, 360, CvType.CV_8UC3, Scalar.all(38.0))
    val rng = Random(seed)
    repeat(370) {
        val pt = Point(rng.nextInt(8,352).toDouble(), rng.nextInt(8,252).toDouble())
        Imgproc.circle(result, pt, rng.nextInt(2,8), Scalar.all(rng.nextInt(65,250).toDouble()),
            if (rng.nextBoolean()) -1 else 2, Imgproc.LINE_AA)
    }
    Imgproc.rectangle(result, Point(111.0,61.0), Point(248.0,198.0), Scalar.all(8.0), -1)
    return result
}

internal enum class Cover { NONE, LCD, DARK, GLARE, HALF, BODY }
internal data class Device(
    val x: Int, val y: Int = 68, val scale: Double = 1.0, val tilt: Int = 9,
    val blue: Boolean = false, val cover: Cover = Cover.NONE, val page: Int = 0
)

internal fun draw(frame: Mat, template: Mat, device: Device): List<Point> = withMats {
    val board = template.clone().temp()
    val color = if (device.blue) Scalar(235.0, 170.0, 40.0) else Scalar(30.0, 180.0, 235.0)
    Imgproc.rectangle(board, lcd[0], lcd[2], color, -1)
    for (column in 0..1) for (row in 0..1) {
        Imgproc.putText(board, ((device.page + column + 2*row) % 10).toString(),
            Point(141.0+column*49, 117.0+row*47), Imgproc.FONT_HERSHEY_SIMPLEX, 1.0, Scalar.all(5.0), 3)
    }
    when (device.cover) {
        Cover.LCD -> Imgproc.rectangle(board, lcd[0], lcd[2], Scalar.all(126.0), -1)
        Cover.DARK -> Imgproc.rectangle(board, lcd[0], lcd[2], Scalar.all(0.0), -1)
        Cover.GLARE -> Imgproc.rectangle(board, lcd[0], lcd[2], Scalar.all(255.0), -1)
        Cover.HALF -> Imgproc.rectangle(board, Point(180.0,60.0), Point(250.0,202.0), Scalar.all(120.0), -1)
        Cover.BODY -> return emptyList()
        Cover.NONE -> Unit
    }
    val t = device.tilt.toDouble()
    val dst = listOf(Point(t,0.0), Point(359.0,t), Point(359.0-t,259.0), Point(0.0,259.0-t/2))
        .map { Point(device.x + device.scale*it.x, device.y + device.scale*it.y) }
    val h = Imgproc.getPerspectiveTransform(MatOfPoint2f(*outline.toTypedArray()).temp(),
        MatOfPoint2f(*dst.toTypedArray()).temp()).temp()
    Imgproc.warpPerspective(board, frame, h, frame.size(), Imgproc.INTER_LINEAR, Core.BORDER_TRANSPARENT)
    project(lcd, h)
}

internal fun scene(template: Mat, vararg devices: Device, run: (Mat, List<List<Point>>) -> Unit) = withMats {
    val frame = Mat(H, W, CvType.CV_8UC3, Scalar.all(18.0)).temp()
    val truth = devices.map { draw(frame, template, it) }.filter { it.isNotEmpty() }
    run(frame, truth)
}
