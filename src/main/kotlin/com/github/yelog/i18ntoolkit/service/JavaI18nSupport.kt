package com.github.yelog.i18ntoolkit.service

import com.intellij.openapi.application.ApplicationManager
import com.intellij.openapi.util.TextRange
import com.intellij.psi.PsiElement

/** Provided by i18n-java.xml when the IDE has Java support. */
interface JavaI18nSupport {
    fun matchLiteral(element: PsiElement): Literal?

    interface Literal {
        val key: String
        val isValidationMessage: Boolean

        val keyRange: TextRange
            get() = TextRange.from(if (isValidationMessage) 2 else 1, key.length)

        fun matchesKey(fullKey: String): Boolean = key == fullKey || fullKey.endsWith(".$key")

        fun valueWithKey(newKey: String): String = if (isValidationMessage) "{$newKey}" else newKey
    }

    companion object {
        fun getInstance(): JavaI18nSupport? =
            ApplicationManager.getApplication().getService(JavaI18nSupport::class.java)
    }
}
