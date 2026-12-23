# SEO data analysis

Before calculating, record the source, property, time window, timezone,
filters, report/search type, row grain, row cap, and known missingness.
Different grains are not additive by default. Keep separate exports separate
until join keys and metric definitions are clear.

## Search Console

Clicks and impressions can be summed across disjoint rows at the same grain.
Aggregate CTR is `sum(clicks) / sum(impressions)`, not an average of row CTRs.
Return unavailable when impressions are zero. For comparable aggregate rows,
use impressions to weight position: `sum(position * impressions) /
sum(impressions)`. Keep the source's meaning of position visible; it is not
an exact universal rank for every impression.

Query-level exports can omit anonymized queries and be capped. A query table
need not sum to property totals. Do not fill the difference with invented
keywords or call it a data defect without checking the source's scope.
Page-level and property-level aggregation may differ, including treatment of
multiple results from one property. Never join totals onto detail and then
sum the duplicated totals.

For changes, compare like windows and filters. Show absolute and relative
change. Relative change from a zero baseline is undefined; report the new
absolute value. Account for weekday mix, reporting lag and seasonality when
interpreting movement. Separate observations, plausible mechanisms and the
test needed to distinguish them.

Useful patterns include high-impression low-CTR pages, pages losing clicks
with stable impressions, query/page intent mismatches, device-specific losses,
and duplicate targets competing for the same task. The interpretation depends
on current source and page evidence; none is automatically an algorithm penalty.

## Generative AI report

Search Console reports AI Overviews and AI Mode together in their own report.
Sources, all read 2026-12-23, are linked under each fact.

- Metrics are clicks, impressions and CTR, by page, country, date or device.
  There is no query list and no position. Report position as unavailable. A
  page table and the chart total can differ, because pages are counted by page
  and the chart by property.
  ([report help](https://support.google.com/webmasters/answer/16984139))
- The file does not say which report it came from. Ask, or record it as
  unknown. Do not add this report to the overall Web report, which already
  includes these features.
- Exports write 0 where the report shows "~" or "-". Do not read such a 0 as a
  measured zero without checking the report.
- In Search Console Insights, query groups gather similar queries. Impression
  share is the part of AI responses for a group that linked to the property. It
  is a range of 20 points, shown only for groups with more than 100
  impressions, and the card is still rolling out to a subset of properties.
  Quote the range, not one number.
  ([December 2026 post](https://developers.google.com/search/blog/2026/12/search-generative-ai-insights))
- The API returns this data with `scope: "generativeAi"`, from May 18, 2026
  onward, without position.
  ([API reference](https://developers.google.com/webmaster-tools/v1/searchanalytics/query))
- No report can mean too few AI impressions, or a property that was excluded
  from Search generative AI features. Check that setting first.

Useful checks: pages with a high CTR and what they share, pages that keep their
impressions between two equal periods, and important query groups with a low
impression share. These are leads for review, not proof of a cause.

## Analytics and conversions

GSC clicks, GA4 sessions and users are different measures. Keep their scopes,
attribution models and date definitions visible. Use the event/conversion
definitions supplied by the user or source. Do not equate all organic sessions
with nonbrand acquisition or count a duplicated conversion across sources twice.

Revenue and lead quality need actual conversion/business evidence. If only
GSC data exists, report search opportunities and propose the measurement
needed to estimate commercial value.

## Backlinks

State whether a row is a link, referring page, referring domain or provider
aggregate. Normalize URLs only in ways justified by the task; a trailing slash
or parameter may identify a distinct resource. Preserve original values for
review. Mark status verified only when an actual source-page check supports it.

Referring-domain quality, anchor distributions and topical relevance need
appropriate fields and samples. Vendor authority/spam metrics are observations
from that vendor, not Google's assessment. Missing vendor rows do not imply
that no other links exist.

## Maps grids

Require a known query, grid layout/area, collection date, observed rank cap,
and cell result state. For an unweighted top-three share, divide observed
top-three cells by all measured cells, including measured not-ranked cells.
Report the measured/scheduled-cell coverage separately. A missing cell is
unknown, not not-ranked. If weights are used, publish their basis and the
weighted denominator. Do not compare grids with different layouts silently.

## Performance

Keep field and lab data separate. Record device, page versus origin scope,
collection period and tool version. A lab run is a specific observation, not
the distribution of all real visitors. Missing field data often reflects
sample availability. It cannot become a fabricated pass/fail result.

## Current source checks

Open the relevant primary documentation for the data supplied, especially if
aggregation or feature definitions changed:

- [Search Analytics API](https://developers.google.com/webmaster-tools/v1/searchanalytics/query)
- [Search Console performance](https://support.google.com/webmasters/answer/7576553)
- [GA4 Data API](https://developers.google.com/analytics/devguides/reporting/data/v1)
- [PageSpeed Insights](https://developers.google.com/speed/docs/insights/v5/about)
- [Chrome UX Report](https://developer.chrome.com/docs/crux)
