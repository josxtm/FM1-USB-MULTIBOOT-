package com.josxtm.visorpr.features.feedback
import org.junit.Assert.*
import org.junit.Test
class DictationTextTest {
    @Test fun appendsWithoutReplacing() { assertEquals(InsertedText("Nota nueva",10),insertDictation("Nota",4,4," nueva ")) }
    @Test fun insertsAtSelection() { assertEquals("a voz c",insertDictation("a b c",2,3,"voz").text) }
    @Test fun emptyKeepsText() { assertEquals("nota",insertDictation("nota",1,3," ").text) }
    @Test fun insertsBetweenWords() { assertEquals("a voz b",insertDictation("ab",1,1,"voz").text) }
}
