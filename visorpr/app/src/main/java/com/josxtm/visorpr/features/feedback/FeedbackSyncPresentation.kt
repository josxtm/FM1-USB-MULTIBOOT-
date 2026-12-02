package com.josxtm.visorpr.features.feedback

/** UI projection only: neither a local queue action nor a network action. */
data class FeedbackSyncPresentation(val title:String,val detail:String,val canQueue:Boolean)

fun presentFeedbackSync(status:FeedbackSyncStatus?,verifiedDestination:Boolean,
    exactPreview:Boolean,busy:Boolean):FeedbackSyncPresentation {
    val ready=verifiedDestination && exactPreview && !busy
    return when(status) {
        null -> FeedbackSyncPresentation("Estado sin comprobar", "Comprueba el paquete y el destino antes de guardar en cola.",false)
        FeedbackSyncStatus.Draft -> FeedbackSyncPresentation("Borrador local",
            if(!verifiedDestination) "Falta verificar la autorización de Feedback."
            else if(!exactPreview) "Comprueba el paquete exacto."
            else if(busy) "Comprobación en curso."
            else "Disponible para guardar en cola; no se enviará todavía.",ready)
        FeedbackSyncStatus.Queued -> FeedbackSyncPresentation("Pendiente de envío","Paquete guardado localmente; sin recibo remoto.",false)
        FeedbackSyncStatus.Sending -> FeedbackSyncPresentation("Enviando","Transferencia activa comprobada.",false)
        FeedbackSyncStatus.ReviewRequired -> FeedbackSyncPresentation("Revisión necesaria","No repetir automáticamente una entrega incierta.",false)
        FeedbackSyncStatus.ChangedSinceReview -> FeedbackSyncPresentation("Paquete distinto o sin verificar","Revisa el contenido exacto; no se reutilizará el consentimiento anterior.",false)
        is FeedbackSyncStatus.RetryScheduled -> FeedbackSyncPresentation("Reintento pendiente","Fecha mínima UTC: ${status.at} · Intentos: ${status.attempts}/5",false)
        is FeedbackSyncStatus.RetryAvailable -> FeedbackSyncPresentation("Reintento disponible","Intentos: ${status.attempts}/5 · Requiere acción de entrega autorizada.",false)
        is FeedbackSyncStatus.Confirmed -> FeedbackSyncPresentation("Sincronización confirmada","Recibo verificado: ${status.commit}",false)
    }
}
