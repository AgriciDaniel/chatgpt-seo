# FLOW stages and routes

Framework and prompt routes adapted from Daniel Agrici, CC BY 4.0:
https://github.com/AgriciDaniel/flow. This adaptation uses the FLOW files
retained in the pinned public Claude SEO tree. The `flow_material` entry in
provenance records that parent commit, source directory and lock-file digest.
A separate current FLOW repository commit was not captured.

Pick the stage from the user's goal, then one workflow. Use the
[stage worksheet](../assets/flow-stage-worksheet.md) unless a Win template fits.

| Stage | Question it answers | Workflows |
| --- | --- | --- |
| Find | Who searches, for what, and which topic comes first? | [seo-cluster](../skills/seo-cluster/SKILL.md) for keywords and topics, [seo-plan](../skills/seo-plan/SKILL.md) for priorities, [seo-sxo](../skills/seo-sxo/SKILL.md) for the audience |
| Leverage | Which real strengths and links can the site use? | [seo-backlinks](../skills/seo-backlinks/SKILL.md) |
| Optimize | What should change on the site? | [seo-content](../skills/seo-content/SKILL.md) for drafts and audits, [seo-content-brief](../skills/seo-content-brief/SKILL.md) for outlines, [seo-programmatic](../skills/seo-programmatic/SKILL.md) for supporting pages, [seo-google](../skills/seo-google/SKILL.md) for CTR, [seo-schema](../skills/seo-schema/SKILL.md), [seo-technical](../skills/seo-technical/SKILL.md), [seo-geo](../skills/seo-geo/SKILL.md) for AI answers |
| Win | Does the page lead to the next step, and is that measured? | [seo-sxo](../skills/seo-sxo/SKILL.md) with a Win template below |
| Local | What does a local business need? | [seo-local](../skills/seo-local/SKILL.md) for pages, [seo-maps](../skills/seo-maps/SKILL.md) for the business profile, [seo-page](../skills/seo-page/SKILL.md) for titles and descriptions |

Use known business facts, audience, locale and sources. Missing measurements
remain unknown. AI detector results do not prove authorship. Audience research
on public forums does not include posting or outreach.

## Win templates

- [Buyer decision brief](../assets/flow-win-bofu.md): offer, audience, objections, proof, sections and appropriate next action.
- [Conversion path review](../assets/flow-win-conversion.md): actual friction, lead quality and measurement evidence.
- [Search and AI discovery review](../assets/flow-win-dual-surface.md): separately assessed readiness and measured outcomes.

## Named routes

All 41 source routes stay in the [route catalog](../assets/flow-routes.json)
with their workflow and template. Open it only when the user names a route. In
the retained snapshot 38 routes share one generic worksheet, so do not present
them as 41 different prompts. No sync command or remote prompt fetch exists.
