package com.josxtm.visorpr.features.feedback

import android.content.Context
import android.graphics.Bitmap
import android.net.Uri
import com.josxtm.visorpr.core.data.FeedbackDao
import com.josxtm.visorpr.core.github.RepositoryWorkspace
import java.io.ByteArrayOutputStream
import java.util.UUID
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

/** Local media boundary: check persisted note ownership before touching a
 * workspace-specific directory. Callers must also hold a current editor lease. */
class ScopedAttachments(context:Context,dao:FeedbackDao,workspace:RepositoryWorkspace) {
    private val notes=ScopedFeedbackStore(dao,workspace)
    private val files=LocalAttachments(context.applicationContext,workspace)
    private suspend fun <T> owned(id:UUID,action:()->T):T {
        require(notes.read(id)!=null) { "Note does not belong to this workspace" }
        return withContext(Dispatchers.IO) { action() }
    }
    suspend fun list(id:UUID)=owned(id) { files.list(id) }
    suspend fun reviewFiles(id:UUID,keys:Set<String>)=owned(id) { files.reviewFiles(id,keys) }
    suspend fun add(id:UUID,uri:Uri)=owned(id) { files.add(id,uri) }
    suspend fun addBytes(id:UUID,mime:String,bytes:ByteArray)=owned(id) { files.addBytes(id,mime,bytes) }
    suspend fun capture(id:UUID,bitmap:Bitmap)=owned(id) {
        require(captureSizeAllowed(bitmap.width,bitmap.height))
        val buffer=ByteArrayOutputStream()
        check(bitmap.compress(Bitmap.CompressFormat.PNG,100,buffer))
        files.addBytes(id,"image/png",buffer.toByteArray())
    }
    suspend fun remove(id:UUID,key:String)=owned(id) { files.remove(id,key) }
    suspend fun preview(id:UUID,key:String)=owned(id) { files.preview(id,key) }
}
