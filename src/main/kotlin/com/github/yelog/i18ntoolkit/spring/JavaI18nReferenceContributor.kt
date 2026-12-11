package com.github.yelog.i18ntoolkit.spring

import com.github.yelog.i18ntoolkit.reference.I18nKeyReference
import com.intellij.patterns.PlatformPatterns
import com.intellij.psi.PsiElement
import com.intellij.psi.PsiLiteralExpression
import com.intellij.psi.PsiReference
import com.intellij.psi.PsiReferenceContributor
import com.intellij.psi.PsiReferenceProvider
import com.intellij.psi.PsiReferenceRegistrar
import com.intellij.util.ProcessingContext

class JavaI18nReferenceContributor : PsiReferenceContributor() {

    override fun registerReferenceProviders(registrar: PsiReferenceRegistrar) {
        registrar.registerReferenceProvider(
            PlatformPatterns.psiElement(PsiLiteralExpression::class.java),
            JavaI18nReferenceProvider()
        )
    }
}

class JavaI18nReferenceProvider : PsiReferenceProvider() {

    override fun getReferencesByElement(
        element: PsiElement,
        context: ProcessingContext
    ): Array<PsiReference> {
        val match = SpringMessagePatternMatcher.extractKey(element) ?: return PsiReference.EMPTY_ARRAY
        return arrayOf(I18nKeyReference(element, match.keyRange, match.key))
    }
}
