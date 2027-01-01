# Weekly page check prompt

For a user who asks for a repeating before and after check. The user creates the
scheduled task; this package does not. Try the prompt once in a normal chat,
then ask ChatGPT to schedule it in the same chat. A scheduled task in a chat
returns to that chat with its earlier results. It keeps no local folder, so
the last result must stay in the chat, a project or an upload.
Source, read 2026-12-23:
[scheduled tasks](https://learn.chatgpt.com/docs/automations).

```text
Every Monday, use SEO-pro to check these pages: [URLs].
For each page record the title, meta description, canonical, robots rules,
main heading, structured data types and whether the page opened.
Compare with your last check in this chat. If there is none, save this one as
the baseline and say so.
Report only what changed, what you could not open, and the one change I should
look at first. Do not guess why traffic moved. Do not change, publish or send
anything.
```

Search Console numbers need a fresh export or a connected read tool for each
run. Without one, leave traffic out of the report.
