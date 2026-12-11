---
name: i18n-toolkit-release
description: 准备或发布 yelog/i18n-toolkit 插件版本，整理更新日志，校验安装包，按请求推送版本标签并跟进 GitHub Release。适用于本仓库的版本准备、正式发布、预发布和已有标签的重试。
---

# I18n Toolkit 发布

“准备 0.1.0”只执行本地准备和验证。“发布 0.1.0 到 GitHub”包含发布提交、标签、推送和线上验证。版本号以本次请求为准。发布产物是 GitHub Release 中的插件 ZIP，Marketplace 由维护者手动上传。

## 准备版本

1. 在仓库根目录读取项目指令、`gradle.properties`、`CHANGELOG.md` 和 `.github/workflows/auto-release.yml`。核对当前分支、上游、暂存区和工作区。核实发布远端对应 `yelog/i18n-toolkit`，保留用户已有改动。获取上游分支和标签，检查待推送的提交及是否已与上游分叉。
2. 从当前提交可达的版本标签中确定上一版。历史标签有 `0.0.6` 和 `v0.0.7` 两种写法，按版本和提交关系选择基线。核对 `git log <上版标签>..HEAD`、实际 diff 和已有的 Unreleased 条目，整理本版改动。若用户未给版本，沿用此项目原有进位规则提出候选，如 `0.0.9 → 0.1.0`。用户指定的正式版或预发布版优先。
3. 对新版本，检查本地、远端的 `v$VERSION` 和 `$VERSION` 标签，以及两种名字的 GitHub Release。区分查询失败和确实不存在。若版本已占用，先确定请求是否要恢复同一次发布。对新版本的外部发布，使用用户指定或已授权按规则选取的目标版本。
4. 更新 `gradle.properties` 的 `pluginVersion`，在 `CHANGELOG.md` 的 `## [Unreleased]` 后整理唯一的 `## X.Y.Z` 或 `## X.Y.Z-rc.1` 标题。用仓库现有的英文风格写用户可感知的变化，把本次条目移入版本节，保留历史记录及留待以后发布的条目。Gradle 从这两个文件生成包内的版本和 HTML 更新说明。
5. 使用 JDK 21 和 Python 3.9 或更高版本，在仓库根目录将 `VERSION` 设为实际版本，运行以下检查。

   ```bash
   python3 -B -m unittest discover -s scripts -p 'test_*.py'
   python3 scripts/release.py --tag "v$VERSION"
   ./gradlew check buildPlugin
   python3 scripts/release.py --tag "v$VERSION" --archive "build/distributions/i18n-toolkit-$VERSION.zip"
   git diff --check
   ```

6. 汇报版本、更新摘要、检查结果和本地安装包路径。仅准备版本的请求到此完成。检查失败时定位具体原因，保留现场。

## 发布到 GitHub

1. 展示目标版本、远端分支以及将推送的提交。沿用当前发布分支及其上游，核对默认目标 `origin/main`。核实本地通过验证的源码与待打标签的提交一致。若有尚未提交的源码、无关暂存改动或已分叉的分支，报告差异并保留现场。只提交已核对的 `gradle.properties` 和 `CHANGELOG.md`，提交信息沿用 `chore(release): prepare vX.Y.Z`。已有对应发布提交时直接核实该提交。
2. 将发布提交 SHA 记为 `RELEASE_SHA`。在该提交创建带注释的标签，只推送发布分支和本次标签。下例使用已核实的 `origin/main`。

   ```bash
   git tag -a "v$VERSION" "$RELEASE_SHA" -m "Release v$VERSION"
   git push --atomic origin "$RELEASE_SHA:refs/heads/main" "refs/tags/v$VERSION"
   ```

   分支保护要求 PR 时，在合并完成后给最终发布提交打标签。恢复中断的推送时，核实已有标签指向同一发布提交。若远端分支已含该提交，只推送仍缺的标签。
3. 使用 `gh run list --workflow auto-release.yml --event push --commit "$RELEASE_SHA" --branch "v$VERSION"` 找到本次运行。等待工作流出现并用 `gh run watch <run-id> --exit-status` 跟进。失败时用 `gh run view <run-id> --log-failed` 查看具体步骤。
4. 用 `gh release view "v$VERSION" --json url,isDraft,isPrerelease,assets` 确认已公开、预发布标志与版本相符，并有非空的 `i18n-toolkit-$VERSION.zip` 附件。返回实际的 Release 和附件下载链接。需要本地副本时，下载到单独目录，用 `python3 scripts/release.py --tag "v$VERSION" --archive <下载文件>` 再次检查。若附件提供 SHA-256，也核对下载文件的摘要。

## 恢复已有标签的发布

先查原标签、对应提交、工作流日志和 Release 状态。已推送且版本资料正确时，重跑失败的 **Auto Release**，或在含此工作流的分支手动运行并传入原标签。手动运行会用原标签的源码和更新日志打包，兼容无 `v` 的历史标签。

上传失败留下的草稿可由同一标签的下一次运行完成。已公开且附件完整时，重试只核实结果。若公开 Release 缺包、标志不符，或标签内的元数据有误，报告对应标签和原因，等待维护者决定如何修复。保留公开附件及其标签指向。
