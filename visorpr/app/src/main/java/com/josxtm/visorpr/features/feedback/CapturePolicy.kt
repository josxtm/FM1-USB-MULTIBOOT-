package com.josxtm.visorpr.features.feedback

fun captureSizeAllowed(width: Int,height: Int): Boolean =
    width in 1..4096 && height in 1..4096 && width.toLong()*height <= 8_000_000L

fun previewSample(width: Int,height: Int): Int? {
    if(width !in 1..32768 || height !in 1..32768) return null
    var sample = 1
    while ((maxOf(width,height)+sample-1)/sample > 512) sample *= 2
    return sample
}

fun canSwitchDraft(state: DraftSaveState,busy: Boolean): Boolean =
    state == DraftSaveState.SAVED_LOCAL && !busy
