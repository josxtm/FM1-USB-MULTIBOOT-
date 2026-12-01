package com.josxtm.visorpr.features.feedback

data class InsertedText(val text: String, val cursor: Int)
fun insertDictation(text: String, start: Int, end: Int, spoken: String): InsertedText {
    require(start in 0..text.length && end in 0..text.length)
    val a = minOf(start,end)
    val b = maxOf(start,end)
    val words = spoken.trim()
    if (words.isEmpty()) return InsertedText(text,end)
    val before = text.substring(0,a)
    val after = text.substring(b)
    val left = if (before.isNotEmpty() && !before.last().isWhitespace() && words.first().isLetterOrDigit()) " " else ""
    val right = if (after.isNotEmpty() && !after.first().isWhitespace() && after.first().isLetterOrDigit()) " " else ""
    val inserted = left + words
    return InsertedText(before + inserted + right + after, before.length + inserted.length)
}
