package com.github.yelog.i18ntoolkit

import com.intellij.json.psi.JsonFile
import com.intellij.json.psi.JsonObject
import com.intellij.openapi.application.ApplicationInfo
import com.intellij.openapi.application.ApplicationManager
import com.intellij.psi.search.searches.ReferencesSearch
import com.intellij.testFramework.fixtures.BasePlatformTestCase
import com.github.yelog.i18ntoolkit.service.I18nCacheService
import com.github.yelog.i18ntoolkit.service.JavaI18nSupport

class JsonFindUsagesTest : BasePlatformTestCase() {
    fun testJsonKeyFindsOnlyMatchingTsxCalls() {
        if (ApplicationInfo.getInstance().build.productCode == "WS") {
            assertNull("WebStorm must exercise the search without Java support", JavaI18nSupport.getInstance())
            assertNull(JavaI18nSupport::class.java.classLoader.getResource("com/intellij/psi/PsiLiteralExpression.class"))
        }
        val translations = myFixture.addFileToProject(
            "src/locales/en.json", """{"title": "Title", "other": "Other"}"""
        ) as JsonFile
        val component = myFixture.addFileToProject(
            "src/Title.tsx", """export function Title() { return <h1>{t('title')}{t('other')}</h1> }"""
        )
        val cache = I18nCacheService.getInstance(project)
        ApplicationManager.getApplication().executeOnPooledThread { cache.refresh() }.get()
        val key = (translations.topLevelValue as JsonObject).findProperty("title")!!

        val usages = myFixture.findUsages(key).filter { it.element?.containingFile == component }
        assertEquals(listOf("'title'"), usages.map { it.element?.text })

        val references = ReferencesSearch.search(key).findAll().filter { it.element.containingFile == component }
        assertEquals(setOf("'title'"), references.map { it.element.text }.toSet())
    }
}
