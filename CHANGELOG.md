<!-- Keep a Changelog guide -> https://keepachangelog.com -->

# i18n-toolkit Changelog

## [Unreleased]

## 0.1.1

Changes since the previous stable release, 0.0.9.

### Fixed
- Vue components keep native code folds in both display modes and show translation folds in replacement mode.
- Find Usages on JSON translation keys works in WebStorm and other IDEs without the Java plugin.
- Renaming a key with multiple references in one file preserves the surrounding text.

### Changed
- The minimum supported JetBrains IDE version is 2024.2 (build 242, Java 21).
- The Vue folding tests now wait for translation refreshes to finish before highlighting the component.

## 0.1.0

### Fixed
- Restored native code folding in Vue files in both display modes while preserving translation previews in templates and scripts.
- Fixed Find Usages from JSON translation keys in WebStorm and other IDEs without the Java plugin.
- Fixed key renames that could overwrite nearby text when a file contained multiple references to the same key.

### Changed
- The minimum supported JetBrains IDE version is now 2024.2 (build 242, Java 21).

## 0.0.9

### Fixed
- Fixed a `NullPointerException` caused by stale editor listeners accessing project settings after plugin reloads.
- Ensured editor, caret, and document listeners are disposed with the project service lifecycle.

### Changed
- Updated the Gradle wrapper and GitHub Actions Java setup used by the release workflow.

## 0.0.8

### Changed
- Automated GitHub Release creation now validates version tags and atomically publishes plugin assets.

### Fixed
- Resolved next-intl namespaces from enclosing React component scopes when `t(...)` is used inside nested callbacks.
- Resolved translation namespaces from the actual lexical binding and prevented nested or sibling functions from contributing unrelated namespaces.
- Prevented the TOML parser's legacy Gson dependency from conflicting with IntelliJ Platform runtime dependencies.

## 0.0.7

### Changed
- Automated GitHub Release creation now builds and attaches the plugin distribution for version tags.

### Fixed
- Resolved next-intl namespaces from enclosing React component scopes when `t(...)` is used inside nested callbacks.
- Resolved translation namespaces from the actual lexical binding and prevented nested or sibling functions from contributing unrelated namespaces.

### Added
- Added end-to-end key creation and translation editing support for YAML/TOML locale files
- Added translation consistency helpers to detect missing locales and batch-create missing entries
- Added safe i18n key rename support across locale declarations and JS/TS/Vue/Java code usages

### Changed
- Refactored missing-key quick fix to use shared key-creation support for consistent behavior across file types
- Improved rename performance by switching to indexed candidate source files with lightweight text pre-filtering

### Fixed
- Blocked key rename when the target key already exists in overlapping locales to avoid accidental overwrite
- Ensured text-based translation file writes are explicitly saved so cache refresh reflects new keys/values immediately
- Resolved next-intl namespaces from outer React component scopes when `t(...)` is used inside nested callbacks.

## 0.0.6
### Added
- Added report generation controls to settings with configurable absolute or project-relative output directories
- Added i18next inline `ns:key` syntax for key resolution, completion, and navigation

### Changed
- Replaced full cache rebuilds with incremental file-level invalidation when translation files change
- Moved cache-driven editor updates to a delayed silent background refresh to reduce flicker while typing
- Updated the Gradle wrapper, Kotlin, IntelliJ Platform Gradle plugin, Qodana, Kover, and CI action dependencies

### Fixed
- Resolved keys against configured default i18next namespaces when no explicit namespace is present
- Refreshed the VFS before opening generated reports and handled file-open failures gracefully

## 0.0.5
### Added
- Java/Spring i18n support for string literal keys, including inline hints, key completion, quick documentation, unresolved-key annotation, and Cmd/Ctrl+Click references
- Module-aware i18n lookup for multi-module projects, with dependency-module fallback when resolving keys
- Detection of Spring message bundles in `src/main/resources` (e.g. `messages.properties`, `messages_zh_CN.properties`)

### Fixed
- Java `LangUtil.get(...)` i18n key completion now auto-popups reliably while typing and no longer loses candidates when completion runs on copied PSI files
- Spring `.properties` translation keys now participate in plugin Find Usages / reference search for Java i18n calls, resolving false "unused key" gray states
- Custom i18n function parsing now accepts Chinese separators (`，` / `；`) in settings and resolves qualified method names case-insensitively (e.g. `LangUtil.get` vs `langUtil.get`)
- Fixed a `StringIndexOutOfBoundsException` in properties key fallback parsing during usage highlighting when caret/element offset lands on a newline boundary

### Changed
- Extended cache snapshot/index structures with per-module translation data to support module-scoped key visibility and resolution
- Added Spring filename locale extraction (`messages_xx[_YY]`) and integrated it into translation file path parsing
- Enabled optional Java plugin dependency registration via `i18n-java.xml` and included `com.intellij.java` in bundled plugin configuration
- Set Kotlin `jvmDefault` to `NO_COMPATIBILITY` to avoid synthetic deprecated bridge methods on interface default APIs

### Compatibility
- Replaced deprecated API paths reported by IntelliJ 2026.1 EAP: removed `CompletionContributor.invokeAutoPopup(...)` override, removed `DynamicPluginListener.checkUnloadPlugin(...)` override, removed explicit `StatusBarWidget.getPresentation(PlatformType)` implementation, and migrated daemon refresh to a non-deprecated restart path with runtime compatibility fallback

## 0.0.4
### Fixed
- In `Translation Only` display mode, translated folds are now re-collapsed immediately when the caret leaves the i18n key during Replace operations

### Changed
- Refactored translation cache refresh to use non-blocking read actions with refresh coalescing to reduce UI-thread work
- Improved Find Usages and reference search performance by scanning indexed source files instead of recursively traversing project directories
- Added cancellation checkpoints in cache build and usage scanning flows to keep the IDE responsive on large projects

## 0.0.3
### Fixed
- Inline translation hints not displaying when files are reopened after being closed
- Inline translation hints not showing when IDEA starts with files already open (especially after long project loading times)
- Inline translation hints disappearing after switching away from IDEA for an extended period and returning
- Added intelligent cache clearing mechanism with 30-second threshold to avoid performance issues from frequent window switching

## 0.0.2
### Fixed
- Navigation behavior: Cmd+Click on i18n function name (e.g., `t`) now preserves default behavior (jump to method declaration) instead of showing translation chooser
- Navigation now only triggers when clicking on the i18n key string or its quotes, not on the function name

### Added
- Translation search popup now remembers last search query and results when reopened
- Search query text is automatically selected for quick replacement when popup opens

## 0.0.1
### Added

- Auto-detects popular i18n frameworks and scans multi-format locale files
- Smart key completion with display-language translation matching
- Inline translation preview, Quick Documentation, and translation search popup
- Go to Declaration/Implementation, cross-locale navigation, and Find Usages
