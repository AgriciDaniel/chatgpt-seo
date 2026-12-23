# Install and start a task

The installable file is linked in the [README](../README.md). It is a portable
plugin ZIP with `plugin.json` at the archive root. GitHub's source-code ZIP
contains the whole repository and is not the installable file.

For a personal copy, open ChatGPT on the web, open Plugins, select **Add**,
then **Upload plugin archive**, and choose the plugin ZIP. If ChatGPT asks you
to add or install it, confirm.
Start a new chat, mention `@SEO-pro`, and give a public URL or a supplied
draft/export with a concrete question. New conversations avoid relying on an
older conversation's selection.

In a managed workspace, an owner or administrator with upload access opens the
Admin console, selects the workspace, opens Plugins, selects **Add**, then
**Upload plugin**.

Choose **Medium** or higher as the reasoning level for audits and file exports.
At that level ChatGPT can create files and use its built-in browser.

An uploaded ZIP is a copy. It does not receive updates by itself. Download the
new ZIP for a new version. If the plugin's details offer **Upload new version**,
use it. Otherwise upload the new ZIP the same way.

The **Upload plugin archive** label was seen on the ChatGPT web screen of a Pro
account on 23 December 2026. OpenAI's help page, read the same day, calls this
step "Add ZIP file". If your screen differs, look for the entry that takes a ZIP.
The screens after the upload, and the managed workspace steps, were not seen.

The other steps follow OpenAI's pages, read on 23 December 2026:
[Plugins in ChatGPT and Codex](https://help.openai.com/en/articles/20001256-plugins-in-chatgpt-and-codex)
and [Chat and Work](https://learn.chatgpt.com/docs/whats-new/chat-and-work).

SEO-pro 0.3.0 has not been tested in ChatGPT. The last host test was of 0.2.16.

The existing private plugin was updated to 0.2.16 and read back on 19 October
2026. That was before OpenAI began merging Work into normal chats on 14 December
2026. Fresh ChatGPT Work desktop conversations exercised its installed skills,
helpers, and native images. See the [0.2.16 acceptance record](releases/0.2.16.json)
for coverage and limitations. Interface labels and availability can vary by
account, workspace, and client.

If the upload option is absent, do not paste the ZIP into an ordinary message
and assume it installs. Check workspace restrictions or use OpenAI support.
This project cannot enable missing account features. Public directory submission
and installation from an approved directory listing are separate milestones.

No local runtime is required for normal ChatGPT use. The nine optional helper
commands need Python 3.10 or newer in an execution-capable host. See the
[runtime contract](../plugins/ai-marketing-hub-seo/references/runtime-and-data.md).

Official reference: [Package your plugin](https://developers.openai.com/plugins/build/plugins).
