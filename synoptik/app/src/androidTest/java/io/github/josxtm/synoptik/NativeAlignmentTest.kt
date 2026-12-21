package io.github.josxtm.synoptik

import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import java.io.RandomAccessFile
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.util.zip.ZipEntry
import java.util.zip.ZipFile
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class NativeAlignmentTest {
    @Test fun opticalPackageAndPermissions() {
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        val pkg = context.packageName
        assertNotNull(opticalFactory)
        @Suppress("DEPRECATION")
        val info = context.packageManager.getPackageInfo(pkg, android.content.pm.PackageManager.GET_PERMISSIONS)
        assertEquals(2L, info.longVersionCode)
        assertTrue(pkg == "io.github.josxtm.synoptik.qa" || pkg == "io.github.josxtm.synoptik.dev")
        assertFalse(context.applicationInfo.flags and android.content.pm.ApplicationInfo.FLAG_ALLOW_BACKUP != 0)
        val permissions = info.requestedPermissions.orEmpty().toSet()
        assertTrue("android.permission.CAMERA" in permissions)
        assertTrue(permissions.toString(), permissions.all {
            it == "android.permission.CAMERA" || it == "$pkg.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION"
        })
        for (notice in listOf("OpenCV-4.12.0", "UVCAndroid-1.0.13")) {
            context.assets.open("notices/$notice.txt").use { assertTrue(it.read() >= 0) }
        }
    }

    // Universal APK, standard ZIP (no ZIP64). Check the installed artifact
    // including transitive JNI dependencies even on the x86_64 emulator.
    @Test fun arm64LibrariesSupport16KiBPages() {
        val path = InstrumentationRegistry.getInstrumentation().targetContext.applicationInfo.sourceDir
        ZipFile(path).use { zip ->
            val libs = zip.entries().asSequence().filter {
                it.name.startsWith("lib/arm64-v8a/") && it.name.endsWith(".so")
            }.associateBy { it.name }
            assertTrue(libs.keys.any { it.endsWith("/libopencv_java4.so") })
            assertTrue(libs.keys.any { it.endsWith("/libUVCCamera.so") })
            RandomAccessFile(path, "r").use { apk ->
                fun block(at: Long, size: Int): ByteBuffer {
                    apk.seek(at)
                    val bytes = ByteArray(size)
                    apk.readFully(bytes)
                    return ByteBuffer.wrap(bytes).order(ByteOrder.LITTLE_ENDIAN)
                }
                val end = block(apk.length() - 22, 22)
                assertEquals(0x06054b50, end.getInt(0))
                var offset = end.getInt(16).toLong()
                val checked = mutableSetOf<String>()
                repeat(end.getShort(10).toInt() and 65535) {
                    val entry = block(offset, 46)
                    assertEquals(0x02014b50, entry.getInt(0))
                    val length = entry.getShort(28).toInt()
                    val name = String(block(offset + 46, length).array(), Charsets.UTF_8)
                    offset += 46 + length + entry.getShort(30) + entry.getShort(32)
                    if (name !in libs) return@repeat
                    assertEquals(ZipEntry.STORED, entry.getShort(10).toInt())
                    val local = entry.getInt(42).toLong()
                    val header = block(local, 30)
                    val start = local + 30 + header.getShort(26) + header.getShort(28)
                    assertEquals(name, 0L, start % 16384)
                    val elf = block(start, 64)
                    assertEquals(183, elf.getShort(18).toInt())
                    var loads = 0
                    for (i in 0 until elf.getShort(56).toInt()) {
                        val segment = block(start + elf.getLong(32) + i * elf.getShort(54), 56)
                        if (segment.getInt(0) == 1) {
                            loads++
                            assertTrue(name, segment.getLong(48) >= 16384)
                            assertEquals(name, 0L, (segment.getLong(8) - segment.getLong(16)) % 16384)
                        }
                    }
                    assertTrue(loads > 0)
                    checked.add(name)
                }
                assertEquals(libs.keys, checked)
            }
        }
    }
}
