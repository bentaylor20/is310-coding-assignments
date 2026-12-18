# Audit of Existing Data: Masella 2017

## Provenance

John Masella’s research, *Racial Salary Discrimination in Major League Baseball: A Closer Look,* analyzes 150 free-agent contracts signed from 2012-2015. The contract terms come from ESPN’s free-agent tracker and player statistics come from Baseball-Referebce. Each observation is one contract for a player who has at least six years of MLB service.

## Method

I read the paper and used it to guide my design decisions during my research. Some decisions I maintained from Masella’s work, while other decisions I decided to change in my project. Below is a table comparing our design decisions by field.

| Field | Masella (2017) | Taylor (2026) |
| :---- | :---- | :---- |
| Time Period | 2012-2015 | 2024-2026 |
| Eligibility | 6+ years of MLB Service | Any major-league free agent |
| Contract Source | ESPN tracker | Bleacher Report tracker |
| Players | Hitters only | Hitters and pitchers |
| Performance | Mean WAR over three most recent seasons | WAR over the singular most recent season |
| Groups | Non-White, assigned by author | Non-US, from Lahman birth country |
| Observations | 150 | 153 |
| Outcome | ln(average annual value) | ln(average annual value) |

## Findings

Even Split: Masella’s data consisted of 76 white and 74 non-white players, a near 50% split compared to my data which had a x% split between US and non-US players. 

Questionable Race Attribution: Masella writes that race “was created by the author” using roster pictures and names. This raises ethical concerns in regards to assuming an individuals identity, specifically their race in data.

No Evidence: In Masella’s model he found that their was not enough evidence to support that their is a definitive gap between salaries for whites and non-whites. However, his Confidence Interval was broad enough that he also could not determine that there is definitively no gap. 

Method cannot be replicated on my data: Due to Masella’s decision to assign race to his dataset of 150 real people from photos and names, and my decision not to, and to use birth country instead our methods aren’t exactly replicable. This allows me to avoid guessing identity but measures something different. While I cannot test racial discrimination, I can test the difference in pathways to the MLB.

## Limits

Both Masella and I have small sample sizes (150 vs 153), so neither study has much power to detect real differences in the data.