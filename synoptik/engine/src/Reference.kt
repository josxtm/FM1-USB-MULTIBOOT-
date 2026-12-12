package synoptik.engine

import org.opencv.core.*
import java.io.*
import java.security.MessageDigest

// Bounded binary format for app-private storage. No pixels, sessions or assignments.
internal class Reference(
    val profile: OpticalProfile,
    val method: Features,
    val screen: List<Point>,
    val points: List<Point>,
    private val data: ByteArray
) {
    fun populate(dst: Mat, type: Int, columns: Int) {
        val count = points.size * columns
        require(data.size == count * (if (type == CvType.CV_32F) 4 else 1))
        dst.create(points.size, columns, type)
        if (type == CvType.CV_32F) {
            val stream = DataInputStream(data.inputStream())
            val values = FloatArray(count) { stream.readFloat() }
            require(values.all { it.isFinite() && it in 0f..512f })
            dst.put(0, 0, values)
        } else {
            require(type == CvType.CV_8U)
            dst.put(0, 0, data)
        }
    }

    companion object {
        private const val MAGIC = 0x53594E01 // SYN, schema 1
        private const val LIMIT = 8 * 1024 * 1024
        private const val HASH = 32

        fun encode(profile: OpticalProfile, method: Features, screen: List<Point>,
                   points: List<Point>, descriptors: Mat): ByteArray {
            require(points.size in 12..8192 && profile.id.length <= 128)
            val bytes = ByteArrayOutputStream()
            DataOutputStream(bytes).use { out ->
                out.writeInt(MAGIC)
                out.writeUTF(Core.VERSION)
                out.writeUTF(method.name)
                out.writeUTF(profile.id)
                out.writeInt(profile.width)
                out.writeInt(profile.height)
                out.writeInt(points.size)
                for (p in screen + points) {
                    out.writeDouble(p.x)
                    out.writeDouble(p.y)
                }
                val n = descriptors.rows() * descriptors.cols()
                if (descriptors.type() == CvType.CV_32F) {
                    val floats = FloatArray(n)
                    descriptors.get(0, 0, floats)
                    for (value in floats) out.writeFloat(value)
                } else {
                    val binary = ByteArray(n)
                    descriptors.get(0, 0, binary)
                    out.write(binary)
                }
            }
            val body = bytes.toByteArray()
            require(body.size <= LIMIT - HASH)
            return body + MessageDigest.getInstance("SHA-256").digest(body)
        }

        fun decode(bytes: ByteArray): Reference {
            require(bytes.size in (HASH + 4)..LIMIT)
            val body = bytes.copyOf(bytes.size - HASH)
            val hash = MessageDigest.getInstance("SHA-256").digest(body)
            require(hash.contentEquals(bytes.copyOfRange(body.size, bytes.size))) { "Invalid reference digest" }
            try {
                DataInputStream(body.inputStream()).use { input ->
                    require(input.readInt() == MAGIC && input.readUTF() == Core.VERSION) { "Incompatible reference" }
                    val method = Features.valueOf(input.readUTF())
                    val profile = OpticalProfile(input.readUTF(), input.readInt(), input.readInt())
                    require(profile.id.length <= 128)
                    val count = input.readInt()
                    require(count in 12..8192)
                    fun point(): Point {
                        val p = Point(input.readDouble(), input.readDouble())
                        require(p.x in 0.0..65535.0 && p.y in 0.0..65535.0)
                        return p
                    }
                    val screen = List(4) { point() }
                    require(validScreen(screen, 65536, 65536, profile.aspect))
                    val points = List(count) { point() }
                    val data = ByteArray(input.available())
                    input.readFully(data)
                    return Reference(profile, method, screen, points, data)
                }
            } catch (e: IOException) {
                throw IllegalArgumentException("Invalid reference payload", e)
            }
        }
    }
}
