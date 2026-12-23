# AI crawlers and access controls

All sources were read on 2026-12-23. Reopen the vendor page before changing a
live site. Names, purposes and robots.txt behavior change.

## Which control does what

| Control | Where it is set | What it changes | What it does not change |
| --- | --- | --- | --- |
| `OAI-SearchBot` | robots.txt | Showing the site in ChatGPT search answers. An opted-out site can still appear as a navigational link | Training |
| `GPTBot` | robots.txt | Use of crawled content for training OpenAI models | ChatGPT search |
| `ChatGPT-User` | robots.txt may not apply, because a user starts the visit | Page visits during a chat | Search inclusion |
| `OAI-AdsBot` | OpenAI's page gives no robots.txt rule | Checks pages submitted as ChatGPT ads | Training |
| `Googlebot` | robots.txt | Crawling for Google Search, including its AI features | Not a way to leave only the AI features |
| Search generative AI control | Search Console settings, whole site | Use and links in AI Overviews, AI Mode and Discover AI features | Ranking in the rest of Search, and training |
| `Google-Extended` | robots.txt | Training and grounding for other Google AI products, such as the Gemini app | Inclusion or ranking in Search |
| `nosnippet`, `max-snippet`, `data-nosnippet` | Page HTML, or an HTTP header for the first two | Text shown in results. `nosnippet` and `max-snippet` also limit direct input to AI Overviews and AI Mode | Crawling and training |
| `noindex` | Page HTML or an HTTP header | Removes the page from Search, AI features included | It works only if the page can be crawled |
| `ClaudeBot` | robots.txt | Use of future content for training Anthropic models | Claude search |
| `Claude-SearchBot`, `Claude-User` | robots.txt | Search quality, and visits a user asks for | Training |
| `PerplexityBot` | robots.txt | Showing the site in Perplexity results | It is not used for model training |
| `Perplexity-User` | Generally ignores robots.txt, because a user starts the visit | Page visits for a user's question | It is not used for model training |

Sources: [OpenAI](https://developers.openai.com/api/docs/bots),
[Google controls](https://developers.google.com/search/docs/fundamentals/gen-ai-controls),
[Google robots rules](https://developers.google.com/search/docs/crawling-indexing/robots-meta-tag),
[Anthropic](https://support.claude.com/en/articles/8896518),
[Perplexity](https://docs.perplexity.ai/docs/resources/perplexity-crawlers).

## Before advising a change

1. Ask what the owner wants: AI search visibility, no training use, or both. A
   common choice is to allow the search bots and disallow the training bots.
2. Read the live robots.txt, robots meta tags and headers. One is not evidence
   for the others. A page blocked in robots.txt cannot show its `noindex`.
3. Name the cost. Blocking a search bot or the Search generative AI control can
   remove the site from answers. Blocking a training bot does not.
4. robots.txt is a request, not access protection. Private data needs a login.
5. Draft the change. The owner publishes it, and OpenAI says its search can
   take about 24 hours to follow a robots.txt update.

## ChatGPT's own browser and firewalls

ChatGPT can visit a site in a cloud browser to do a task for a user. This is
separate from the crawlers above, and a firewall can block it. OpenAI documents
allow rules for Akamai, Cloudflare, HUMAN and Vercel, which verify its signed
requests themselves. For another firewall, check the `Signature` and
`Signature-Input` headers against OpenAI's public keys and require
`Signature-Agent` to be `"https://chatgpt.com"`. A user-agent string alone is
easy to fake. Allowing these visits should not switch off other protections.

Source: [cloud browser access](https://developers.openai.com/commerce/agent-access).
