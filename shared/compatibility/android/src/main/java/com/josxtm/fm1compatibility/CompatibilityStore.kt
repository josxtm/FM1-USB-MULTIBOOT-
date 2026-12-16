package com.josxtm.fm1compatibility

import android.content.Context
import android.net.Uri
import android.os.Handler
import android.os.Looper
import android.os.Process
import android.util.AtomicFile
import org.json.JSONArray
import org.json.JSONObject
import java.io.ByteArrayOutputStream
import java.io.File
import java.io.IOException
import java.util.concurrent.ScheduledThreadPoolExecutor
import java.util.concurrent.ScheduledFuture
import java.util.concurrent.TimeUnit

data class CompatibilityState(
    val data: CompatibilityData = CompatibilityData(),
    val pending: List<CompatibilityOutbox.Entry> = emptyList(),
    val synced: List<CompatibilityOutbox.Entry> = emptyList(),
    val pendingCount: Long = 0,
    val hasKey: Boolean = false,
    val message: String = "",
)

/** Each application owns its database, cache and Android Keystore alias namespace. */
class CompatibilityStore(context: Context, private val source: String) {
    private val app = context.applicationContext
    private val handler = Handler(Looper.getMainLooper())
    private val worker = ScheduledThreadPoolExecutor(1) { task ->
        Thread({
            Process.setThreadPriority(Process.THREAD_PRIORITY_BACKGROUND)
            task.run()
        }, "FM1 compatibility")
    }.apply {
        setExecuteExistingDelayedTasksAfterShutdownPolicy(false)
        removeOnCancelPolicy = true
    }
    private val outbox by lazy { CompatibilityOutbox(app) }
    private val credentials by lazy { CompatibilityCredentials(app) }
    private val cache by lazy { AtomicFile(File(app.noBackupFilesDir, "fm1-compatibility-catalog.json")) }
    private val transport = SheetsTransport { credentials.read() }
    private val observers = mutableSetOf<(CompatibilityState) -> Unit>()
    private var remote = CompatibilityData()
    private var hasKey = false
    private var retries = 0
    private var scheduled: ScheduledFuture<*>? = null
    private var closed = false
    private var latest = CompatibilityState()

    init {
        require(source == "SCREEN" || source == "ANALIZER")
        run {
            remote = runCatching {
                CompatibilityData.parse(JSONObject(String(cache.readFully(), Charsets.UTF_8)))
            }.getOrElse {
                app.assets.open("fm1-compatibility-seed.json").bufferedReader().use { reader ->
                    CompatibilityData.parse(JSONObject(reader.readText()))
                }
            }
            val key = runCatching { credentials.read() }
            hasKey = !key.getOrNull().isNullOrEmpty()
            emit(if (key.isFailure) "Vuelve a introducir la clave de la API" else "")
            if (hasKey && outbox.pendingCount() > 0) schedule(2)
        }
    }

    fun observe(observer: (CompatibilityState) -> Unit): () -> Unit {
        observers += observer
        observer(latest)
        return { observers -= observer }
    }

    fun save(row: List<String>) = run {
        outbox.enqueue(source, row)
        emit("Prueba guardada en este dispositivo")
        if (hasKey) schedule(2)
    }

    fun setKey(value: String?) = run {
        credentials.write(value)
        hasKey = value != null
        retries = 0
        scheduled?.cancel(false)
        scheduled = null
        emit(if (hasKey) "Clave guardada" else "Clave eliminada")
        if (hasKey && outbox.pendingCount() > 0) schedule(2)
    }

    fun refresh() = run {
        emit("Consultando catálogo…")
        refreshCache()
        emit("Catálogo actualizado")
    }

    fun synchronize() = run {
        retries = 0
        scheduled?.cancel(false)
        scheduled = null
        sync()
    }

    fun exportPending(uri: Uri) = run {
        val pending = outbox.pending(500).filter { it.source == source }
        check(outbox.pendingCount() <= pending.size) { "Demasiadas pruebas pendientes para exportar juntas" }
        val document = JSONObject().put("schemaVersion", 1).put("source", source)
            .put("rows", JSONArray(pending.map { JSONArray(it.row) }))
        val data = document.toString(2).toByteArray(Charsets.UTF_8)
        require(data.size <= BACKUP_LIMIT)
        app.contentResolver.openOutputStream(uri, "wt")?.use { it.write(data) } ?: error("Archivo inaccesible")
        emit("${pending.size} pruebas pendientes exportadas")
    }

    fun importPending(uri: Uri) = run {
        val data = app.contentResolver.openInputStream(uri)?.use { input ->
            val result = ByteArrayOutputStream()
            val buffer = ByteArray(8192)
            while (true) {
                val count = input.read(buffer)
                if (count < 0) break
                require(result.size() + count <= BACKUP_LIMIT)
                result.write(buffer, 0, count)
            }
            result.toByteArray()
        }
            ?: error("Archivo inaccesible")
        val document = JSONObject(String(data, Charsets.UTF_8))
        require(document.get("schemaVersion") == 1 && document.getString("source") == source)
        val rows = document.getJSONArray("rows")
        require(rows.length() <= 500)
        val entries = (0 until rows.length()).map {
            val cells = CompatibilityData.cells(rows.getJSONArray(it))
            CompatibilityData.validateRow(source, cells)
            CompatibilityOutbox.Entry(cells[0], source, cells)
        }
        outbox.importPending(entries, source)
        emit("Copia local importada")
        if (hasKey && outbox.pendingCount() > 0) schedule(2)
    }

    fun close() {
        closed = true
        observers.clear()
        worker.execute { outbox.close() }
        worker.shutdown()
    }

    private fun schedule(seconds: Long) {
        if (scheduled?.isDone == false || worker.isShutdown) return
        scheduled = worker.schedule({
            scheduled = null
            try {
                sync()
            } catch (_: Exception) {
                emit("No se pudo leer la cola. Vuelve a intentarlo")
            }
        }, seconds, TimeUnit.SECONDS)
    }

    private fun sync() {
        if (!hasKey) {
            emit("Configura la clave para sincronizar")
            return
        }
        emit("Sincronizando pruebas…")
        try {
            flushCompatibilityOutbox(outbox, source, limit = 1, publish = transport::publish)
            retries = 0
            if (outbox.pendingCount() > 0) schedule(1) else emit("Pruebas sincronizadas")
        } catch (error: Exception) {
            val retryable = if (error is ApiHttpError) error.status == 429 || error.status >= 500 else error is IOException
            if (retryable) {
                schedule(15L shl retries.coerceAtMost(6))
                retries = (retries + 1).coerceAtMost(6)
                emit("Sin conexión con la API. Pruebas pendientes de reintento")
            } else {
                emit("Error de sincronización. Revisa la clave y los datos")
            }
        }
    }

    private fun refreshCache() {
        val response = transport.read()
        val parsed = CompatibilityData.parse(response)
        val file = cache.startWrite()
        try {
            file.write(response.toString().toByteArray(Charsets.UTF_8))
            cache.finishWrite(file)
        } catch (error: Exception) {
            cache.failWrite(file)
            throw error
        }
        remote = parsed
    }

    private fun run(operation: () -> Unit) {
        worker.execute {
            try {
                operation()
            } catch (error: Exception) {
                val status = when (error) {
                    is ApiHttpError -> "La API devolvió HTTP ${error.status}"
                    is IOException -> "No se pudo acceder a la API o al archivo"
                    else -> "Operación rechazada. Revisa la clave o el formato de los datos"
                }
                runCatching { emit(status) }
            }
        }
    }

    private fun emit(message: String) {
        val state = CompatibilityState(remote, outbox.pending(100), outbox.history(), outbox.pendingCount(), hasKey, message)
        handler.post {
            if (!closed) {
                latest = state
                observers.toList().forEach { it(state) }
            }
        }
    }

    companion object {
        private const val BACKUP_LIMIT = 2_000_000
    }
}

/** A duplicate acknowledgement from the server closes the same local UUID. */
internal fun flushCompatibilityOutbox(
    outbox: CompatibilityOutbox,
    source: String,
    limit: Int = 50,
    publish: (String, List<String>) -> Boolean,
) {
    for (entry in outbox.pending(limit).filter { it.source == source }) {
        publish(entry.source, entry.row)
        outbox.acknowledge(entry.id)
    }
}
