package com.github.yelog.i18ntoolkit

import com.intellij.codeInsight.folding.CodeFoldingManager
import com.intellij.openapi.actionSystem.IdeActions
import com.intellij.openapi.application.impl.NonBlockingReadActionImpl
import com.intellij.testFramework.PlatformTestUtil
import com.intellij.testFramework.StartupActivityTestUtil
import com.intellij.testFramework.TestDataPath
import com.intellij.testFramework.fixtures.BasePlatformTestCase
import com.github.yelog.i18ntoolkit.service.I18nCacheService
import com.github.yelog.i18ntoolkit.settings.I18nDisplayMode
import com.github.yelog.i18ntoolkit.settings.I18nSettingsState

@TestDataPath("\$CONTENT_ROOT/src/test/testData")
class VueFoldingTest : BasePlatformTestCase() {
    fun testInlineKeepsNativeFolds() = checkVueFolding(I18nDisplayMode.INLINE)

    fun testReplaceKeepsNativeAndTranslationFolds() = checkVueFolding(I18nDisplayMode.TRANSLATION_ONLY)

    private fun checkVueFolding(mode: I18nDisplayMode) {
        myFixture.addFileToProject(
            "src/locales/en.json",
            """{"title":"Title","welcome":"Welcome","greeting":"Hello"}"""
        )
        val settings = I18nSettingsState.getInstance(project).state
        val previousMode = settings.displayMode
        try {
            settings.displayMode = mode
            myFixture.configureByFile("folding/Greeting.vue")
            // Startup and locale-file changes can queue an editor reparse. Finish both before highlighting.
            StartupActivityTestUtil.waitForProjectActivitiesToComplete(project)
            I18nCacheService.getInstance(project).refresh()
            NonBlockingReadActionImpl.waitForAsyncTaskCompletion()
            PlatformTestUtil.dispatchAllInvocationEventsInIdeEventQueue()

            val file = myFixture.file
            assertEquals("Vue", file.language.id)
            val source = file.text
            // Vue template interpolations receive their folds during the IDE's injected highlighting pass.
            myFixture.doHighlighting()
            val editor = myFixture.editor
            val folding = CodeFoldingManager.getInstance(project)
            folding.updateFoldRegions(editor)

            for (block in listOf("{\n  return t('greeting')\n}", "{\n  color: red;\n}")) {
                val start = source.indexOf(block)
                val region = folding.findFoldRegion(editor, start, start + block.length)
                assertNotNull("Missing native fold for $block", region)
            }
            for ((key, translation) in mapOf("title" to "Title", "welcome" to "Welcome", "greeting" to "Hello")) {
                val literal = "'$key'"
                val start = source.indexOf(literal)
                val region = folding.findFoldRegion(editor, start, start + literal.length)
                if (mode == I18nDisplayMode.TRANSLATION_ONLY) {
                    assertEquals("Translation for $key", "'$translation'", region?.placeholderText)
                    assertEquals("Default fold state for $key", true, folding.isCollapsedByDefault(region!!))
                } else {
                    assertNull("Unexpected translation fold for $key", region)
                }
            }

            editor.caretModel.moveToOffset(source.indexOf("<section>") + "<section".length)
            myFixture.performEditorAction(IdeActions.ACTION_COLLAPSE_REGION)
            val child = source.indexOf("<span")
            assertTrue(editor.foldingModel.isOffsetCollapsed(child))
            myFixture.performEditorAction(IdeActions.ACTION_EXPAND_REGION)
            assertFalse(editor.foldingModel.isOffsetCollapsed(child))
        } finally {
            settings.displayMode = previousMode
        }
    }

    override fun getTestDataPath() = "src/test/testData"
}
